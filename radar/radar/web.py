from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Form, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from .config import load_settings
from .db import Database
from .openrouter import Scanner
from .research import OpenRouterResearcher


settings = load_settings()
db = Database(settings.database_path)
scanner = Scanner(settings, db)
researcher = OpenRouterResearcher(settings, db)
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parent.parent / "templates"))


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.initialize()
    yield


app = FastAPI(title="OpenRouter Service Radar", lifespan=lifespan)


@app.get("/", response_class=HTMLResponse)
async def home(
    request: Request,
    q: str = "",
    new: bool = False,
    researched: str = Query("all", pattern="^(all|yes|no)$"),
    best: str = Query("all", pattern="^(all|yes|no)$"),
    good: str = Query("all", pattern="^(all|yes|no)$"),
    tag: str = "",
):
    services = db.list_services(limit=300, query=q, only_new=new, researched=researched, best=best, good=good, tag=tag)
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "services": services,
            "stats": db.stats(),
            "q": q,
            "only_new": new,
            "researched": researched,
            "best": best,
            "good": good,
            "tag": tag,
            "model": settings.research_model,
            "api_key_set": bool(settings.openrouter_api_key),
        },
    )


@app.get("/service/{app_id}", response_class=HTMLResponse)
async def service_page(request: Request, app_id: int):
    service = db.get_service(app_id)
    if not service:
        raise HTTPException(404, "Service not found")
    return templates.TemplateResponse(
        request, "service.html",
        {"service": service, "model": settings.research_model, "api_key_set": bool(settings.openrouter_api_key)},
    )


@app.post("/actions/scan")
async def action_scan(model_limit: int = Form(0)):
    report = await scanner.scan(scan_models=True, model_limit=max(0, min(model_limit, 10000)))
    return JSONResponse(report.__dict__)


@app.post("/actions/research/{app_id}")
async def action_research(
    app_id: int, mode: str = Form("hybrid"), model: str = Form(""),
):
    service = db.get_service(app_id)
    if not service:
        raise HTTPException(404, "Service not found")
    try:
        await researcher.research(service, mode=mode, model=model or None)
    except Exception as exc:
        db.save_research_error(app_id, model or settings.research_model, mode, str(exc))
        raise HTTPException(502, str(exc)) from exc
    return RedirectResponse(f"/service/{app_id}", status_code=303)


@app.post("/actions/label/{app_id}")
async def action_label(app_id: int, good: bool = Form(False), tag: str = Form("")):
    if not db.update_user_label(app_id, good, tag):
        raise HTTPException(404, "Service not found")
    return {"ok": True, "app_id": app_id, "user_good": good, "user_tag": tag.strip()}


@app.post("/actions/seen/{app_id}")
async def action_seen(app_id: int):
    db.mark_seen(app_id)
    return RedirectResponse(f"/service/{app_id}", status_code=303)


@app.get("/api/services")
async def api_services(
    q: str = "", new: bool = False,
    researched: str = Query("all", pattern="^(all|yes|no)$"),
    best: str = Query("all", pattern="^(all|yes|no)$"),
    good: str = Query("all", pattern="^(all|yes|no)$"),
    tag: str = "",
    limit: int = Query(100, ge=1, le=1000), offset: int = Query(0, ge=0),
):
    return {"data": db.list_services(limit, offset, q, new, researched, best, good, tag), "stats": db.stats()}


@app.get("/api/services/{app_id}")
async def api_service(app_id: int):
    service = db.get_service(app_id)
    if not service:
        raise HTTPException(404, "Service not found")
    return service


@app.get("/health")
async def health():
    return {"status": "ok", "database": str(settings.database_path), "stats": db.stats()}
