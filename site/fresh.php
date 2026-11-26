<?php
/* AI Spy — «Новые»: свежие проекты OpenRouter с признаками продукта.
   Исследовательский шум (eval/бенчмарк-обвязки, чужие хостинги) отсеивается на сервере. */
declare(strict_types=1);
error_reporting(E_ALL & ~E_DEPRECATED & ~E_NOTICE);
// Public filtered feed; no operator workspace state is shown here.

const HELPER = '/usr/bin/python3 /var/lib/aispy/openrouter-radar/tools/aispy_helper.py';

function aispy_call(string $action, array $params): array
{
    $req = json_encode(['action' => $action, 'params' => $params], JSON_UNESCAPED_UNICODE);
    $raw = shell_exec(HELPER . ' ' . escapeshellarg($req) . ' 2>&1');
    if ($raw === null || trim($raw) === '') {
        return ['error' => 'helper failed'];
    }
    $lines = array_values(array_filter(array_map('trim', explode("\n", $raw))));
    $json = json_decode((string)end($lines), true);
    return is_array($json) ? $json : ['error' => 'bad helper output'];
}

function e(?string $s): string { return htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8'); }

function nfmt(float|int|string|null $n): string
{
    $n = (float)$n;
    if ($n >= 1e12) return round($n / 1e12, 2) . 'T';
    if ($n >= 1e9) return round($n / 1e9, 1) . 'B';
    if ($n >= 1e6) return round($n / 1e6, 1) . 'M';
    if ($n >= 1e3) return round($n / 1e3, 1) . 'K';
    return (string)(int)$n;
}

$days = max(1, min((int)($_GET['days'] ?? 30), 365));
$res  = aispy_call('fresh', ['days' => $days, 'limit' => 200]);
$rows = $res['data'] ?? [];
?>
<!doctype html>
<html lang="ru" data-bs-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Новые проекты — AI Spy</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@6.0.0-alpha.1/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-B/GM4XqrwHnWXNOWMbloTmrYXZg10cakYGmpfsR/bbzQ6JAJI4ihuyADKLnBgrCe" crossorigin="anonymous">
<link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" rel="stylesheet">
<link href="portal.css" rel="stylesheet">
<style>
 body{background:#0b0f17}
 .navbar-brand{font-weight:700;letter-spacing:.5px}
 .proj{border:1px solid #1f2937;border-radius:12px;padding:14px 16px;margin-bottom:12px;background:#0f1524}
 .proj:hover{border-color:#4d7cff}
 .proj h2{font-size:16px;margin:0 0 6px}
 .meta{color:#8b98ad;font-size:12px}
 .chip{display:inline-block;border:1px solid #2b3648;border-radius:999px;padding:1px 9px;font-size:11px;
       color:#9fb0c9;margin:2px 4px 2px 0}
 .num{color:#7dd3fc;font-weight:600}
 .fresh{color:#4ade80;font-size:11px;border:1px solid #14532d;border-radius:999px;padding:1px 8px;margin-left:6px}
</style>
</head>
<body>
<aside class="portal-sidebar" id="portalSidebar">
 <a class="portal-brand" href="index.php#/"><i class="bi bi-radar"></i><span>AI SPY<small class="d-block text-secondary fw-normal" style="font-size:9px;letter-spacing:.14em">GLOBAL INTELLIGENCE</small></span></a>
 <div class="portal-caption">Discover</div>
 <a class="portal-link" href="index.php#/"><i class="bi bi-grid-1x2"></i>Overview</a>
 <a class="portal-link" href="index.php#/base"><i class="bi bi-globe2"></i>Project universe</a>
 <a class="portal-link" href="index.php#/categories"><i class="bi bi-collection"></i>Categories</a>
 <a class="portal-link active" href="fresh.php"><i class="bi bi-stars"></i>New launches</a>
 <a class="portal-link" href="projects.php"><i class="bi bi-github"></i>Open source</a>
 <div class="portal-caption">Intelligence</div>
 <a class="portal-link" href="index.php#/charts"><i class="bi bi-graph-up-arrow"></i>Market pulse</a>
 <div class="portal-profile"><i class="bi bi-globe2 me-2"></i>Public read-only portal</div>
</aside>
<main class="portal-main">
<header class="portal-bar"><button class="btn btn-sm btn-outline-secondary portal-toggle" onclick="document.getElementById('portalSidebar').classList.toggle('open')"><i class="bi bi-list"></i></button><strong>New launches</strong><span class="ms-auto text-secondary small">Filtered to product-like services with activity</span></header>
<div class="portal-content">
 <div class="d-flex flex-wrap gap-2 mb-3 align-items-center">
  <?php foreach ([7 => 'за неделю', 14 => 'за 2 недели', 30 => 'за месяц', 90 => 'за 3 месяца'] as $d => $label): ?>
   <a class="btn btn-sm <?= $d === $days ? 'btn-info' : 'btn-outline-info' ?>" href="?days=<?= $d ?>"><?= e($label) ?></a>
  <?php endforeach; ?>
  <span class="text-secondary small ms-3">отсеяны eval-прогоны, бенчмарки и чужие хостинги; показаны только приложения с собственным доменом и трафиком</span>
 </div>

 <?php if (!$rows): ?>
  <div class="alert alert-secondary">Пусто: за выбранный период продуктов не нашлось.</div>
 <?php endif; ?>

 <?php foreach ($rows as $s):
    $site = (string)($s['main_url'] ?? '') ?: (string)($s['origin_url'] ?? '');
    $cats = array_slice((array)($s['categories'] ?? []), 0, 4);
    $age  = (int)round((time() - strtotime((string)($s['created'] ?? 'now'))) / 86400);
 ?>
  <div class="proj">
   <h2>
    <?= e((string)$s['title']) ?>
    <span class="fresh"><?= $age ?> дн. с запуска</span>
   </h2>
   <div class="meta mb-1">
    <span class="num"><?= nfmt($s['tokens'] ?? 0) ?></span> токенов ·
    <span class="num"><?= nfmt($s['req'] ?? 0) ?></span> запросов ·
    моделей в работе: <?= (int)($s['models'] ?? 0) ?> ·
    создан <?= e(substr((string)($s['created'] ?? ''), 0, 10)) ?>
    <?php if (!empty($s['repo'])): ?>
     · код: <a href="https://github.com/<?= e((string)$s['repo']) ?>" target="_blank" rel="noopener"><?= e((string)$s['repo']) ?></a>
       <?= $s['stars'] !== null ? '★' . nfmt($s['stars']) : '' ?> <?= e((string)($s['language'] ?? '')) ?>
    <?php endif; ?>
   </div>
   <?php if (trim((string)($s['description'] ?? '')) !== ''): ?>
    <div class="meta mb-1"><?= e(mb_substr(trim((string)$s['description']), 0, 260)) ?></div>
   <?php endif; ?>
   <div class="mb-1">
    <?php foreach ($cats as $c): ?><span class="chip"><?= e((string)$c) ?></span><?php endforeach; ?>
    <?php if ($site): ?><span class="chip"><a class="link-info" href="<?= e($site) ?>" target="_blank" rel="noopener"><?= e(parse_url($site, PHP_URL_HOST) ?: $site) ?></a></span><?php endif; ?>
   </div>
  </div>
 <?php endforeach; ?>
</div>
</div></main>
<script defer src="/vibemetrics-consent.js"></script>
</body>
</html>
