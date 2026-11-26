#!/usr/bin/env python3
"""Еженедельный пересчёт shortlist (research.is_best) из ВСЕХ сервисов по рубрике (Э2.1+Э2.2).
Shortlist = комбинация сигналов, где AIStar — ТОЛЬКО ОДИН из сигналов (вместе с confidence и
операторскими selection/rating/monetization). Рубрика из RATING.md: капы гигант-платформ.
Разнообразие (Э2.2): лимит MAX_PER_CLUSTER сервисов одного кластера/типа в топе, чтобы не было
10 вариаций одной ниши. Кластер определяется по categories_json + keyword-карте типа продукта
по title/main_feature (для сервисов без категории).
Правило: пересчёт из полной выборки (ВСЕ research.status='ok'); топ с разнообразием кластеров;
идемпотентно. Запуск (крон, понедельник 06:30):
  sg www-data -c "python3 tools/recalc_shortlist.py"
"""
import json, os, sqlite3, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'radar.sqlite3')
TOP = 300              # размер shortlist
MAX_PER_CLUSTER = 8    # Э2.2: не больше 8 вариаций одного кластера в топе

# keyword-карта типов продукта (нижний регистр) — для услуг без категории
CLUSTER_KEYWORDS = [
    ('chat',       ['chat', 'чат', 'conversation', 'собеседник', 'диалог', 'мессенджер', 'messenger']),
    ('roleplay',   ['roleplay', 'ролеплей', 'персонаж', 'character', 'anime', 'companion', 'ai girlfriend', 'waifu']),
    ('agent-cli',  ['cli', 'терминал', 'command-line', 'shell']),
    ('coding',     ['code', 'код', 'coding', 'developer', 'программир', 'ide', 'github', 'gitlab', 'кодинг']),
    ('image-gen',  ['image', 'изображен', 'картин', 'фото', 'photo', 'image-gen', 'генераци изображ']),
    ('video',      ['video', 'видео', 'клип', 'clip', 'image-to-video', 'морфинг']),
    ('voice',      ['voice', 'голосо', 'tts', 'speech', 'говор', 'stt', 'astt']),
    ('phone-ai',   ['телефон', 'звонок', 'call', 'телефони', 'receptionist', 'voip', 'twilio', 'telnyx']),
    ('agent',      ['agent', 'агент', 'автоном', 'автоматизац', 'workflow', 'рабочий процесс', 'автопилот', 'сценарий']),
    ('search',     ['search', 'поиск', 'поисков', 'web search', 'research', 'ресерч']),
    ('email',      ['email', 'почт', 'письм', 'inbox', 'рассылка']),
    ('writing',    ['writing', 'написан', 'текст', 'сочинени', 'blog', 'контент', 'copy', 'письмен']),
    ('legal',      ['юрид', 'legal', 'закон', 'договор']),
    ('meeting',    ['meeting', 'встреч', 'совещан']),
    ('school',     ['учеб', 'learn', 'обучен', 'tutor', 'репетитор', 'экзамен', 'study', 'школ']),
    ('business',   ['бизнес', 'финанс', 'бухгалтер', 'account', 'hr', 'рекрут', 'crm', 'sales', 'маркетинг']),
    ('game',       ['игр', 'game', 'геймплей', 'rpg']),
    ('data',       ['данн', 'data', 'аналитик', 'analytics', 'электронн таблиц', 'spreadsheet']),
    ('shopping',   ['покуп', 'шопинг', 'товар', 'магазин', 'купоны', 'shopping']),
    ('social',     ['соцсет', 'social', 'дискорд', 'discord', 'telegram', 'твиттер', 'twitter']),
]

def cluster_of(title, feature, categories):
    if categories:
        return 'cat:' + categories[0]
    blob = ' '.join([str(x or '') for x in (title, feature)]).lower()
    if not blob:
        return 'other'
    for name, keys in CLUSTER_KEYWORDS:
        if any(k in blob for k in keys):
            return name
    return 'other'

def main():
    con = sqlite3.connect(DB, timeout=30)
    con.execute('PRAGMA busy_timeout=20000')
    rows = con.execute("""
        SELECT r.app_id, r.aistar, r.aistar_breakdown, r.confidence,
               s.selection_flag, s.operator_rating, s.monetization_score,
               s.title, r.main_feature, s.categories_json
        FROM research r JOIN services s USING(app_id)
        WHERE r.status='ok'""").fetchall()

    scored = []
    for (app_id, aistar, bd, conf, sel, op_rate, mon,
         title, feature, cats_json) in rows:
        try:
            cats = json.loads(cats_json or '[]') or []
        except (ValueError, TypeError):
            cats = []
        cluster = cluster_of(title, feature, cats)
        # AIStar — один из сигналов (серверный aistar уже включает капы гигант-платформ)
        ai = aistar if isinstance(aistar, (int, float)) else 0
        aistar_sig = max(0, min(5, ai)) / 5.0
        conf_sig = max(0, min(100, conf or 0)) / 100.0
        op_sig = 0.0
        op_count = 0
        if sel:
            op_sig += 1.0; op_count += 1
        if isinstance(op_rate, (int, float)) and op_rate:
            op_sig += min(5, op_rate) / 5.0; op_count += 1
        if isinstance(mon, (int, float)) and mon is not None:
            op_sig += max(0, min(100, mon)) / 100.0; op_count += 1
        op_sig = (op_sig / op_count) if op_count else None
        composite = 0.55 * aistar_sig + 0.45 * conf_sig
        if op_sig is not None:
            composite = 0.4 * composite + 0.6 * op_sig
        scored.append((app_id, composite, cluster))

    # сортировка по композиту (полная выборка)
    scored.sort(key=lambda x: x[1], reverse=True)

    # greedy-отбор с разнообразием: берём лучших по композиту, но не более MAX_PER_CLUSTER
    # из одного кластера; переполненный кластер копим в fallback и добиваем топ до 300 после.
    top_ids = []
    cluster_used = {}
    fallback = []
    for app_id, composite, cluster in scored:
        if len(top_ids) >= TOP:
            break
        if cluster_used.get(cluster, 0) >= MAX_PER_CLUSTER:
            fallback.append((app_id, composite, cluster))
            continue
        top_ids.append(app_id)
        cluster_used[cluster] = cluster_used.get(cluster, 0) + 1

    # добить топ до 300 из fallback (чтобы shortlist остался полным), лимит уже не режет
    for app_id, _, _ in fallback:
        if len(top_ids) >= TOP:
            break
        top_ids.append(app_id)

    top_ids = set(top_ids)
    con.execute('UPDATE research SET is_best=0 WHERE status=\'ok\'')
    ph = ','.join('?' * len(top_ids))
    con.execute(f'UPDATE research SET is_best=1 WHERE app_id IN ({ph})', list(top_ids))
    con.commit()

    n_top = con.execute('SELECT COUNT(*) FROM research WHERE status=\'ok\' AND is_best=1').fetchone()[0]
    n_clusters = sum(1 for v in cluster_used.values() if v > 0)
    print(f'shortlist: {n_top} из {len(scored)} сервисов; '
          f'уникальных кластеров в топе: {n_clusters}, лимит на кластер: {MAX_PER_CLUSTER}')
    dist = sorted(cluster_used.items(), key=lambda x: -x[1])[:12]
    print('кластеры в топе:', ', '.join(f'{k}={v}' for k, v in dist))
    return 0

if __name__ == '__main__':
    sys.exit(main())
