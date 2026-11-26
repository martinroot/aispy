<?php
/* AI Spy — «Проекты с открытыми репозиториями».
   Отдельная страница: сервисы радара, у которых найден публичный репозиторий,
   с пояснением что это, кто владелец (юзер/организация) и чем проект занимается.
   Данные берём напрямую у python-хелпера (тот же путь, что и api.php), поэтому
   данные публичные; никаких операторских оценок и приватных заметок здесь нет. */
declare(strict_types=1);
error_reporting(E_ALL & ~E_DEPRECATED & ~E_NOTICE);
// Public repository catalog; writes and operator research remain behind the API session guard.

const HELPER = '/usr/bin/python3 /var/lib/aispy/openrouter-radar/tools/aispy_helper.py';

function aispy_oss(array $params): array
{
    $req = json_encode(['action' => 'oss', 'params' => $params], JSON_UNESCAPED_UNICODE);
    $raw = shell_exec(HELPER . ' ' . escapeshellarg($req) . ' 2>&1');
    if ($raw === null || trim($raw) === '') {
        return ['error' => 'helper failed'];
    }
    $lines = array_values(array_filter(array_map('trim', explode("\n", $raw))));
    $json = json_decode((string)end($lines), true);
    return is_array($json) ? $json : ['error' => 'bad helper output'];
}

function e(?string $s): string
{
    return htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8');
}

function nfmt(float|int|string|null $n): string
{
    $n = (float)$n;
    if ($n >= 1e12) return round($n / 1e12, 1) . 'T';
    if ($n >= 1e9) return round($n / 1e9, 1) . 'B';
    if ($n >= 1e6) return round($n / 1e6, 1) . 'M';
    if ($n >= 1e3) return round($n / 1e3, 1) . 'K';
    return (string)(int)$n;
}

$q     = trim((string)($_GET['q'] ?? ''));
$lang  = trim((string)($_GET['lang'] ?? ''));
$host  = trim((string)($_GET['host'] ?? ''));
$sort  = trim((string)($_GET['sort'] ?? 'stars'));
$dir   = ($_GET['dir'] ?? 'desc') === 'asc' ? 'asc' : 'desc';
$per   = 60;
$page  = max(1, (int)($_GET['page'] ?? 1));

$res = aispy_oss([
    'q' => $q, 'lang' => $lang, 'host' => $host, 'sort' => $sort, 'dir' => $dir,
    'limit' => $per, 'offset' => ($page - 1) * $per,
]);
$rows     = $res['data'] ?? [];
$total    = (int)($res['total'] ?? 0);
$langs    = $res['languages'] ?? [];
$hosts    = $res['hosts'] ?? [];
$coverage = $res['coverage'] ?? [];
$pages    = max(1, (int)ceil($total / $per));

function qs(array $over): string
{
    $base = ['q' => $_GET['q'] ?? '', 'lang' => $_GET['lang'] ?? '', 'host' => $_GET['host'] ?? '',
             'sort' => $_GET['sort'] ?? 'stars', 'dir' => $_GET['dir'] ?? 'desc', 'page' => $_GET['page'] ?? 1];
    return '?' . http_build_query(array_filter(array_merge($base, $over), static fn($v) => $v !== '' && $v !== null));
}
?>
<!doctype html>
<html lang="ru" data-bs-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Проекты с открытым кодом — AI Spy</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@6.0.0-alpha.1/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-B/GM4XqrwHnWXNOWMbloTmrYXZg10cakYGmpfsR/bbzQ6JAJI4ihuyADKLnBgrCe" crossorigin="anonymous">
<link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" rel="stylesheet">
<link href="portal.css" rel="stylesheet">
<style>
 body{background:#0b0f17}
 .navbar-brand{font-weight:700;letter-spacing:.5px}
 .proj{border:1px solid #1f2937;border-radius:12px;padding:14px 16px;margin-bottom:12px;background:#0f1524}
 .proj:hover{border-color:#4d7cff}
 .proj h2{font-size:17px;margin:0 0 6px}
 .fav{width:20px;height:20px;border-radius:4px;vertical-align:-4px}
 .meta{color:#8b98ad;font-size:12px}
 .chip{display:inline-block;border:1px solid #2b3648;border-radius:999px;padding:1px 9px;font-size:11px;color:#9fb0c9;margin:2px 4px 2px 0}
 .explain{color:#c8d3e4;font-size:13px;margin:8px 0 6px}
 .repo{font-size:12px;font-family:ui-monospace,Menlo,monospace}
 .stars{color:#ffc44d;font-weight:600}
</style>
</head>
<body>
<aside class="portal-sidebar" id="portalSidebar">
 <a class="portal-brand" href="index.php#/"><i class="bi bi-radar"></i><span>AI SPY<small class="d-block text-secondary fw-normal" style="font-size:9px;letter-spacing:.14em">GLOBAL INTELLIGENCE</small></span></a>
 <div class="portal-caption">Discover</div>
 <a class="portal-link" href="index.php#/"><i class="bi bi-grid-1x2"></i>Overview</a>
 <a class="portal-link" href="index.php#/base"><i class="bi bi-globe2"></i>Project universe</a>
 <a class="portal-link" href="index.php#/categories"><i class="bi bi-collection"></i>Categories</a>
 <a class="portal-link" href="fresh.php"><i class="bi bi-stars"></i>New launches</a>
 <a class="portal-link active" href="projects.php"><i class="bi bi-github"></i>Open source</a>
 <div class="portal-caption">Intelligence</div>
 <a class="portal-link" href="index.php#/charts"><i class="bi bi-graph-up-arrow"></i>Market pulse</a>
 <div class="portal-profile"><i class="bi bi-globe2 me-2"></i>Public read-only portal</div>
</aside>
<main class="portal-main">
<header class="portal-bar"><button class="btn btn-sm btn-outline-secondary portal-toggle" onclick="document.getElementById('portalSidebar').classList.toggle('open')"><i class="bi bi-list"></i></button><strong>Open-source projects</strong><span class="ms-auto text-secondary small">Repositories, owners and project signals</span></header>
<div class="portal-content">
 <div class="section-note mb-3">Repositories linked to tracked AI products: <b class="text-info"><?= (int)($coverage['total'] ?? 0) ?></b> found · <b class="text-info"><?= (int)($coverage['enriched'] ?? 0) ?></b> enriched · <b class="text-info"><?= (int)($coverage['with_stars'] ?? 0) ?></b> with stars</div>
 <div class="container-fluid px-0 pb-5">

 <form class="row g-2 align-items-center mb-3" method="get">
  <div class="col-auto"><input class="form-control form-control-sm" style="width:300px" name="q"
        value="<?= e($q) ?>" placeholder="поиск: название, описание, owner/repo…"></div>
  <div class="col-auto">
   <select class="form-select form-select-sm" name="lang">
    <option value="">язык: любой</option>
    <?php foreach ($langs as $l): ?>
     <option value="<?= e((string)$l) ?>" <?= $l === $lang ? 'selected' : '' ?>><?= e((string)$l) ?></option>
    <?php endforeach; ?>
   </select>
  </div>
  <div class="col-auto">
   <select class="form-select form-select-sm" name="host">
    <option value="">хост: любой</option>
    <?php foreach ($hosts as $h): ?>
     <option value="<?= e((string)$h['host']) ?>" <?= ($h['host'] ?? '') === $host ? 'selected' : '' ?>>
      <?= e((string)$h['host']) ?> (<?= (int)$h['c'] ?>)
     </option>
    <?php endforeach; ?>
   </select>
  </div>
  <div class="col-auto">
   <select class="form-select form-select-sm" name="sort">
    <?php foreach (['stars' => 'по звёздам', 'requests' => 'по запросам', 'recent' => 'по свежести коммитов',
                    'seen' => 'по дате обнаружения', 'name' => 'по названию'] as $k => $label): ?>
     <option value="<?= e($k) ?>" <?= $k === $sort ? 'selected' : '' ?>><?= e($label) ?></option>
    <?php endforeach; ?>
   </select>
  </div>
  <div class="col-auto">
   <select class="form-select form-select-sm" name="dir">
    <option value="desc" <?= $dir === 'desc' ? 'selected' : '' ?>>убыв.</option>
    <option value="asc" <?= $dir === 'asc' ? 'selected' : '' ?>>возр.</option>
   </select>
  </div>
  <div class="col-auto"><button class="btn btn-sm btn-outline-info">Показать</button></div>
  <div class="col-auto"><a class="btn btn-sm btn-outline-secondary" href="projects.php">Сбросить</a></div>
  <div class="col-auto ms-auto text-secondary small">найдено: <?= $total ?> · стр. <?= $page ?> из <?= $pages ?></div>
 </form>

 <?php if (($res['error'] ?? '') !== ''): ?>
  <div class="alert alert-danger">Ошибка данных: <?= e($res['error']) ?></div>
 <?php endif; ?>

 <?php if (!$rows): ?>
  <div class="alert alert-secondary">Ничего не найдено. Обогащение репозиториев идёт постепенно
   (GitHub отдаёт 60 запросов/час без токена) — попробуй позже или сними фильтры.</div>
 <?php endif; ?>

 <?php foreach ($rows as $s):
    $owner     = (string)($s['owner'] ?? '');
    $ownerType = ($s['owner_type'] ?? '') === 'Organization' ? 'организация' : (($s['owner_type'] ?? '') === 'User' ? 'пользователь' : 'владелец');
    $hostName  = (string)($s['host'] ?? 'github.com');
    $full      = (string)($s['full_name'] ?? ($owner . '/' . ($s['repo'] ?? '')));
    $repoUrl   = 'https://' . $hostName . '/' . $full;
    $ownerUrl  = 'https://' . $hostName . '/' . $owner;
    $what      = trim((string)($s['repo_description'] ?? '')) ?: trim((string)($s['description'] ?? ''));
    $site      = (string)($s['main_url'] ?? '') ?: (string)($s['origin_url'] ?? '');
    $cats      = array_slice((array)($s['categories'] ?? []), 0, 5);
    $topics    = array_slice((array)($s['topics'] ?? []), 0, 8);
    $parts     = [];
    if ($s['language'])  { $parts[] = 'написано на ' . $s['language']; }
    if ($owner)          { $parts[] = $ownerType . ' ' . $owner; }
    if ($s['license'])   { $parts[] = 'лицензия ' . $s['license']; }
    if ($s['stars'] !== null) { $parts[] = nfmt($s['stars']) . ' звёзд'; }
    if ($s['forks'] !== null) { $parts[] = nfmt($s['forks']) . ' форков'; }
    if ($s['pushed_at']) { $parts[] = 'последний коммит ' . substr((string)$s['pushed_at'], 0, 10); }
    if ((int)($s['archived'] ?? 0) === 1) { $parts[] = 'архивный (не развивается)'; }
    if ($cats)           { $parts[] = 'категории: ' . implode(', ', $cats); }
    if ((int)($s['reqs'] ?? 0) > 0) { $parts[] = 'в радаре ' . nfmt($s['reqs']) . ' запросов / ' . nfmt($s['tokens']) . ' токенов'; }
    if ($s['first_seen_at']) { $parts[] = 'замечен ' . substr((string)$s['first_seen_at'], 0, 10); }
    $fetch = (string)($s['fetch_status'] ?? '');
    if ($fetch !== '' && $fetch !== 'ok' && $fetch !== 'parsed') { $parts[] = 'данные репозитория: ' . $fetch; }
 ?>
  <div class="proj">
   <h2>
    <?php if (!empty($s['favicon_url'])): ?><img class="fav" src="<?= e((string)$s['favicon_url']) ?>" alt=""><?php endif; ?>
    <?= e((string)$s['title']) ?>
    <?php if ($s['stars'] !== null): ?><span class="stars ms-2 small">★ <?= nfmt($s['stars']) ?></span><?php endif; ?>
   </h2>
   <?php if ($what): ?><div class="explain"><?= e(mb_substr($what, 0, 400)) ?></div><?php endif; ?>
   <div class="meta mb-2">
    <span class="repo">
     репозиторий: <a href="<?= e($repoUrl) ?>" target="_blank" rel="noopener"><?= e($full) ?></a>
     · владелец: <a href="<?= e($ownerUrl) ?>" target="_blank" rel="noopener"><?= e($owner) ?></a> (<?= e($ownerType) ?>)
    </span>
    <?php if ($site): ?> · <a href="<?= e($site) ?>" target="_blank" rel="noopener">сайт сервиса</a><?php endif; ?>
    <?php if ($s['homepage']): ?> · <a href="<?= e((string)$s['homepage']) ?>" target="_blank" rel="noopener">homepage репозитория</a><?php endif; ?>
   </div>
   <div class="mb-1"><?php foreach ($cats as $c): ?><span class="chip"><?= e((string)$c) ?></span><?php endforeach;
     foreach ($topics as $t): ?><span class="chip">#<?= e((string)$t) ?></span><?php endforeach; ?></div>
   <div class="meta"><?= e(implode(' · ', $parts)) ?></div>
  </div>
 <?php endforeach; ?>

 <?php if ($pages > 1): ?>
  <nav><ul class="pagination pagination-sm">
   <?php for ($p = max(1, $page - 3); $p <= min($pages, $page + 3); $p++): ?>
    <li class="page-item <?= $p === $page ? 'active' : '' ?>">
     <a class="page-link" href="<?= e(qs(['page' => $p])) ?>"><?= $p ?></a>
    </li>
   <?php endfor; ?>
  </ul></nav>
 <?php endif; ?>
</div>
</div></main>
<script defer src="/vibemetrics-consent.js"></script>
</body>
</html>
