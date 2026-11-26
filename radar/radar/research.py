from __future__ import annotations

import asyncio
import ipaddress
import json
import re
import socket
from dataclasses import dataclass
from html import unescape
from typing import Any
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from .config import Settings
from .db import Database


RELEVANT_LINK_WORDS = (
    "pricing", "price", "features", "feature", "product", "about",
    "тариф", "цены", "возможност", "продукт", "о нас",
)


@dataclass
class SitePage:
    url: str
    title: str
    description: str
    text: str


def _safe_url(url: str) -> str:
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Only public http/https URLs are supported")
    return parsed.geturl()


async def _assert_public_host(url: str) -> None:
    host = urlparse(url).hostname
    if not host:
        raise ValueError("URL has no host")
    try:
        addresses = await asyncio.to_thread(socket.getaddrinfo, host, None)
    except socket.gaierror as exc:
        raise ValueError(f"DNS lookup failed for {host}") from exc
    for entry in addresses:
        address = ipaddress.ip_address(entry[4][0])
        if not address.is_global:
            raise ValueError(f"Refusing non-public address for {host}")


class SiteScraper:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def _fetch(self, client: httpx.AsyncClient, url: str) -> httpx.Response:
        current = _safe_url(url)
        for _ in range(6):
            await _assert_public_host(current)
            response = await client.get(
                current,
                headers={"User-Agent": self.settings.user_agent, "Accept": "text/html,application/xhtml+xml"},
                follow_redirects=False,
            )
            if response.status_code in {301, 302, 303, 307, 308}:
                target = response.headers.get("location")
                if not target:
                    break
                current = _safe_url(urljoin(current, target))
                continue
            response.raise_for_status()
            content_type = response.headers.get("content-type", "")
            if "html" not in content_type.lower():
                raise ValueError(f"Not an HTML page: {content_type}")
            return response
        raise ValueError("Too many redirects")

    @staticmethod
    def _parse(response: httpx.Response) -> tuple[SitePage, list[str]]:
        soup = BeautifulSoup(response.text[:2_000_000], "html.parser")
        for tag in soup(["script", "style", "noscript", "svg", "template"]):
            tag.decompose()
        title = soup.title.get_text(" ", strip=True) if soup.title else ""
        meta = soup.find("meta", attrs={"name": re.compile("description", re.I)})
        if not meta:
            meta = soup.find("meta", attrs={"property": "og:description"})
        description = str(meta.get("content", "")).strip() if meta else ""
        text = "\n".join(
            line.strip() for line in soup.get_text("\n", strip=True).splitlines() if line.strip()
        )
        text = unescape(text)[:24_000]
        links: list[str] = []
        base_host = urlparse(str(response.url)).hostname
        for anchor in soup.find_all("a", href=True):
            label = anchor.get_text(" ", strip=True).lower()
            href = str(anchor.get("href", ""))
            candidate = urljoin(str(response.url), href)
            parsed = urlparse(candidate)
            if parsed.scheme in {"http", "https"} and parsed.hostname == base_host:
                haystack = f"{label} {parsed.path}".lower()
                if any(word in haystack for word in RELEVANT_LINK_WORDS):
                    clean = parsed._replace(fragment="").geturl()
                    if clean not in links and clean != str(response.url):
                        links.append(clean)
        return SitePage(str(response.url), title, description, text), links

    async def scrape(self, url: str, max_pages: int = 3) -> list[SitePage]:
        timeout = httpx.Timeout(self.settings.site_timeout_seconds, connect=self.settings.site_timeout_seconds)
        pages: list[SitePage] = []
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await self._fetch(client, url)
            first, links = self._parse(response)
            pages.append(first)
            for link in links[: max(0, max_pages - 1)]:
                try:
                    response = await self._fetch(client, link)
                    page, _ = self._parse(response)
                    pages.append(page)
                except Exception:
                    continue
        return pages


class OpenRouterResearcher:
    def __init__(self, settings: Settings, db: Database):
        self.settings = settings
        self.db = db
        self.scraper = SiteScraper(settings)

    @staticmethod
    def _extract_json(text: str) -> dict[str, Any]:
        clean = text.strip()
        clean = re.sub(r"^```(?:json)?\s*", "", clean, flags=re.I)
        clean = re.sub(r"\s*```$", "", clean)
        try:
            value = json.loads(clean)
        except json.JSONDecodeError:
            start, end = clean.find("{"), clean.rfind("}")
            if start < 0 or end <= start:
                raise ValueError("Model did not return a JSON object")
            value = json.loads(clean[start:end + 1])
        if not isinstance(value, dict):
            raise ValueError("Model response is not an object")
        return value

    @staticmethod
    def _message_text(message: dict[str, Any]) -> str:
        content = message.get("content") or ""
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            return "\n".join(
                str(block.get("text", "")) for block in content
                if isinstance(block, dict) and block.get("type") in {"text", "output_text"}
            )
        return str(content)

    @staticmethod
    def _annotation_urls(message: dict[str, Any]) -> list[str]:
        urls: list[str] = []
        for annotation in message.get("annotations") or []:
            if not isinstance(annotation, dict):
                continue
            candidate = annotation.get("url")
            if not candidate and isinstance(annotation.get("url_citation"), dict):
                candidate = annotation["url_citation"].get("url")
            if candidate and candidate not in urls:
                urls.append(candidate)
        return urls

    def _prompt(self, service: dict[str, Any], pages: list[SitePage], mode: str) -> str:
        site_blob = "\n\n".join.join(
            f"URL: {page.url}\nTITLE: {page.title}\nDESCRIPTION: {page.description}\nTEXT:\n{page.text[:2500]}"
            for page in pages
        )
        return f"""
Ты исследователь новых AI-сервисов. Проанализируй продукт строго по предоставленному
сайту и, если доступен web search, найди дополнительные независимые сведения.
Не додумывай отсутствующие факты. Отделяй факты от осторожных выводов.
Если конкретного факта (цена, выручка, рынок, кто платит) нет в источниках — пиши дословно
«не найдено», а не заполняй пробел предположением. Для monetization (цена/тарифы) и любых
сведений о выручке/рынке/спросе ОБЯЗАТЕЛЬНО приведи в sources ссылку на источник факта;
если источника нет — «не найдено», цену/выручку не выдумывай.

OpenRouter app:
- name: {service.get('title')}
- description: {service.get('description') or ''}
- url: {service.get('main_url') or service.get('origin_url') or ''}
- discovery mode: {mode}

Содержимое публичного сайта:
{site_blob or '(сайт не удалось получить; используй web search)'}

Верни ТОЛЬКО валидный JSON без markdown:
{{
  "site_title": "название",
  "site_description": "что это за сервис, 1 предложение",
  "main_feature": "одна главная фишка продукта",
  "core_idea": "какую задачу решает, 1 предложение",
  "target_audience": "кто платящий пользователь",
  "monetization": "тарифы или вероятная модель; явно укажи если неизвестно",
  "replicability": "что и на каких API/моделях можно воспроизвести (общий план, без деталей)",
  "confidence": 0,
  "summary": "вывод 1-2 предложения: стоит ли следить",
  "sources": ["https://..."]
}}

confidence — целое число 0..100. В sources включай только реально использованные URL;
для цены/выручки/рынка sources обязателен, иначе «не найдено».
""".strip()

    async def research(
        self, service: dict[str, Any], mode: str = "hybrid", model: str | None = None,
    ) -> dict[str, Any]:
        if mode not in {"site", "search", "hybrid"}:
            raise ValueError("mode must be site, search or hybrid")
        if not self.settings.openrouter_api_key:
            raise RuntimeError("Set OPENROUTER_API_KEY in .env")
        selected_model = (model or self.settings.research_model).strip()
        if not selected_model or len(selected_model) > 200:
            raise ValueError("Invalid model name")
        url = service.get("main_url") or service.get("origin_url")
        pages: list[SitePage] = []
        scrape_error = ""
        if mode in {"site", "hybrid"} and url:
            try:
                pages = await self.scraper.scrape(url)
            except Exception as exc:
                scrape_error = str(exc)
        if mode == "site" and not pages:
            raise RuntimeError(f"Site scraping failed: {scrape_error or 'no URL'}")

        payload: dict[str, Any] = {
            "model": selected_model,
            "messages": [
                {"role": "system", "content": "Ты точный продуктовый аналитик. Возвращай только JSON."},
                {"role": "user", "content": self._prompt(service, pages, mode)},
            ],
            "max_tokens": 900,
        }
        if mode in {"search", "hybrid"}:
            payload["tools"] = [{
                "type": "openrouter:web_search",
                "parameters": {
                    "engine": self.settings.web_search_engine,
                    "max_results": self.settings.web_search_max_results,
                    "max_total_results": self.settings.web_search_max_results,
                },
            }]

        headers = {
            "Authorization": f"Bearer {self.settings.openrouter_api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": self.settings.app_url,
            "X-OpenRouter-Title": self.settings.app_title,
        }
        timeout = httpx.Timeout(120.0, connect=20.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload
            )
            response.raise_for_status()
            result = response.json()
        message = result["choices"][0]["message"]
        usage = result.get("usage") or {}
        raw = self._message_text(message)
        data = self._extract_json(raw)
        sources = data.get("sources") if isinstance(data.get("sources"), list) else []
        for page in pages:
            if page.url not in sources:
                sources.append(page.url)
        for annotation_url in self._annotation_urls(message):
            if annotation_url not in sources:
                sources.append(annotation_url)
        data["sources"] = sources
        try:
            data["confidence"] = max(0, min(100, int(data.get("confidence") or 0)))
        except (TypeError, ValueError):
            data["confidence"] = 0
        data["scrape_error"] = scrape_error
        data["_usage"] = usage
        self.db.save_research(
            int(service["app_id"]), selected_model, mode, data, raw
        )
        return data

    async def research_batch_api(
        self, limit: int = 10, only_new: bool = True,
        force: bool = False, mode: str = "site",
        model: str = "openai/gpt-6-luna:batch",
        poll_seconds: int = 10,
    ) -> dict[str, Any]:
        """Research candidates through OpenRouter's asynchronous Batch API."""
        if not self.settings.openrouter_api_key:
            raise RuntimeError("Set OPENROUTER_API_KEY in .env")
        if mode not in {"site", "hybrid"}:
            raise ValueError("Batch research supports site or hybrid; OpenRouter web search is unavailable in Batch API")
        candidates = list(self.db.research_candidates(limit, only_new, force))
        if not candidates:
            return {"selected": 0, "researched": 0, "batch_id": None, "usage": {}, "errors": []}
        requests: list[dict[str, Any]] = []
        pages_by_id: dict[str, list[SitePage]] = {}
        scrape_errors: dict[str, str] = {}
        for service in candidates:
            app_id = str(service["app_id"])
            pages: list[SitePage] = []
            scrape_error = ""
            url = service.get("main_url") or service.get("origin_url")
            if url:
                try:
                    pages = await self.scraper.scrape(url)
                except Exception as exc:
                    scrape_error = str(exc)
            if mode == "site" and not pages and url:
                scrape_errors[app_id] = scrape_error or "site scraping failed"
            pages_by_id[app_id] = pages
            requests.append({
                "custom_id": app_id,
                "body": {
                    "model": model,
                    "messages": [
                        {"role": "system", "content": "Ты точный продуктовый аналитик. Возвращай только JSON."},
                        {"role": "user", "content": self._prompt(service, pages, mode)},
                    ],
                    "max_tokens": 900,
                },
            })
        headers = {
            "Authorization": f"Bearer {self.settings.openrouter_api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": self.settings.app_url,
            "X-OpenRouter-Title": self.settings.app_title,
        }
        batch_body = {
            "endpoint": "/v1/chat/completions", "model": model,
            "completion_window": "24h", "requests": requests,
        }
        timeout = httpx.Timeout(120.0, connect=20.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                "https://openrouter.ai/api/beta/batches", headers=headers, json=batch_body
            )
            response.raise_for_status()
            batch = response.json()
            batch_id = batch["id"]
            while True:
                await asyncio.sleep(max(1, poll_seconds))
                status_response = await client.get(
                    f"https://openrouter.ai/api/beta/batches/{batch_id}", headers=headers
                )
                status_response.raise_for_status()
                batch = status_response.json()
                if batch.get("status") in {"completed", "failed", "cancelled", "expired"}:
                    break
        errors: list[dict[str, Any]] = []
        done = 0
        results_by_id = {str(item.get("custom_id")): item for item in (batch.get("results") or [])}
        for service in candidates:
            app_id = str(service["app_id"])
            item = results_by_id.get(app_id)
            if not item or (item.get("response") or {}).get("status_code") != 200:
                error = (item or {}).get("error") or batch.get("error") or "Batch request failed"
                self.db.save_research_error(int(app_id), model, "batch", str(error))
                errors.append({"app_id": int(app_id), "title": service["title"], "error": str(error)})
                continue
            response_body = (item.get("response") or {}).get("body") or {}
            message = ((response_body.get("choices") or [{}])[0].get("message") or {})
            raw = self._message_text(message)
            try:
                data = self._extract_json(raw)
                sources = data.get("sources") if isinstance(data.get("sources"), list) else []
                for page in pages_by_id.get(app_id, []):
                    if page.url not in sources:
                        sources.append(page.url)
                data["sources"] = sources
                try:
                    data["confidence"] = max(0, min(100, int(data.get("confidence") or 0)))
                except (TypeError, ValueError):
                    data["confidence"] = 0
                data["scrape_error"] = scrape_errors.get(app_id, "")
                self.db.save_research(int(app_id), model, "batch", data, raw)
                done += 1
            except Exception as exc:
                self.db.save_research_error(int(app_id), model, "batch", str(exc))
                errors.append({"app_id": int(app_id), "title": service["title"], "error": str(exc)})
        usage = batch.get("usage") or {}
        return {
            "selected": len(candidates), "researched": done, "batch_id": batch_id,
            "status": batch.get("status"), "request_counts": batch.get("request_counts"),
            "usage": usage, "errors": errors,
        }

    async def research_batch(
        self, limit: int = 10, only_new: bool = True,
        force: bool = False, mode: str = "hybrid", model: str | None = None,
    ) -> dict[str, Any]:
        candidates = list(self.db.research_candidates(limit, only_new, force))
        done = 0
        errors: list[dict[str, Any]] = []
        usage_totals = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
        for service in candidates:
            try:
                result = await self.research(service, mode, model=model)
                usage = result.get("_usage") or {}
                for key in usage_totals:
                    usage_totals[key] += int(usage.get(key) or 0)
                done += 1
            except Exception as exc:
                self.db.save_research_error(
                    int(service["app_id"]), model or self.settings.research_model, mode, str(exc)
                )
                errors.append({"app_id": service["app_id"], "title": service["title"], "error": str(exc)})
        return {"selected": len(candidates), "researched": done, "usage": usage_totals, "errors": errors}
