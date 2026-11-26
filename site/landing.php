<?php
/* Микро-лендинг кандидата в MVP (Э3.1). GET ?id=<app_id>.
   Тянет данные через api.php?action=landing&id=..., рендерит demo/mock + цена + CTA,
   каждое событие (view/demo_start/cta_clicks) отправляет в track с referrer и ua. */
error_reporting(E_ALL & ~E_DEPRECATED & ~E_NOTICE);
require __DIR__ . '/auth.php';
aispy_auth_guard();
$id = (int)($_GET['id'] ?? 0);
// абсолютный серверный URL каталога (file_get_contents локальным путём не видит $_GET)
$https = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') || ($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https';
$host  = $_SERVER['HTTP_HOST'] ?? 'hotbabestube.ru';
$base  = ($https ? 'https' : 'http') . '://' . $host . dirname($_SERVER['SCRIPT_NAME'] ?? '/aispy/landing.php');
$API = rtrim($base, '/') . '/api.php';

function fetch_landing($api, $id) {
    $url = $api . '?action=landing&id=' . $id;
    $ctx = stream_context_create(['http' => ['timeout' => 60]]);
    $raw = @file_get_contents($url, false, $ctx);
    if (!$raw) return null;
    $j = json_decode($raw, true);
    return isset($j['ok'], $j['landing']) ? $j['landing'] : null;
}
$L = $id ? fetch_landing($API, $id) : null;
$notFound = !$L;
$title    = $L['title'] ?? '';
$feat     = $L['main_feature'] ?? '';
$idea     = $L['core_idea'] ?? '';
$aud      = $L['target_audience'] ?? '';
$price    = $L['price'] ?: 'по запросу';
$note     = $L['price_note'] ?? '';
$url_orig = $L['main_url'] ?: ($L['origin_url'] ?? '#');
$url_orig = htmlspecialchars($url_orig, ENT_QUOTES);
?>
<!doctype html><html lang="ru"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title><?= htmlspecialchars($title ? $title.' — микро-лендинг' : 'Кандидат не найден') ?></title>
<style>
 body{font-family:system-ui,Segoe UI,Roboto,sans-serif;margin:0;background:#0f172a;color:#e2e8f0}
 .wrap{max-width:760px;margin:0 auto;padding:32px 20px 60px}
 h1{font-size:30px;line-height:1.2;margin:6px 0 10px}
 .sub{color:#94a3b8;font-size:15px}
 .price{font-size:26px;font-weight:800;color:#38bdf8}
 .mock{border:1px solid #334155;border-radius:12px;padding:22px;background:#1e293b;margin:22px 0;min-height:150px}
 .mock input{width:72%;padding:10px;border-radius:8px;border:1px solid #475569;background:#0f172a;color:#e2e8f0}
 .mock button{padding:10px 16px;border-radius:8px;border:0;background:#38bdf8;color:#082f49;font-weight:700;cursor:pointer}
 .cta-row{display:flex;gap:12px;flex-wrap:wrap;margin:18px 0}
 .cta{flex:1;min-width:200px;padding:14px;border-radius:10px;border:0;font-size:16px;font-weight:700;cursor:pointer;text-decoration:none;text-align:center}
 .cta.primary{background:#38bdf8;color:#082f49}
 .cta.ghost{background:#334155;color:#e2e8f0}
 .card{background:#1e293b;border:1px solid #334155;border-radius:12px;padding:18px;margin:14px 0}
 .hint{color:#94a3b8;font-size:12px;margin-top:8px}
 #analyticsLog{color:#64748b;font-size:11px;margin-top:24px;white-space:pre-wrap}
 .ok{color:#4ade80}.no{color:#f87171}
</style></head>
<body><div class="wrap">
<?php if ($notFound): ?>
  <h1>🔎 Кандидат не найден</h1>
  <p class="sub">Nужен <code>?id=&lt;app_id&gt;</code> исследованного сервиса в статусе пайплайна.</p>
<?php else: ?>
  <span class="sub">микро-лендинг · demo/mock · MVP-кандидат</span>
  <h1><?= htmlspecialchars($title) ?></h1>
  <p class="sub"><?= htmlspecialchars($feat ?: $idea ?: '') ?></p>

  <div class="card"><b>Демо (mock)</b>
    <div class="mock">
      <div style="margin-bottom:8px;color:#cbd5e1" id="mockLabel">Попробуй — это интерактивная заглушка:</div>
      <input id="mockIn" placeholder="Введи запрос…">
      <button onclick="runMock()">▶ Выполнить</button>
      <div id="mockOut" class="hint" style="margin-top:12px;min-height:20px">(результат появится здесь после нажатия)</div>
    </div>
  </div>

  <div class="card"><b>Цена</b>
    <div class="price"><?= htmlspecialchars($price) ?></div>
    <?php if ($note): ?><div class="sub"><?= htmlspecialchars($note) ?></div><?php endif; ?>
  </div>

  <div class="cta-row">
    <button class="cta primary" onclick="tapCta('get_started')">🚀 Начать бесплатно</button>
    <button class="cta ghost" onclick="tapCta('book_demo')">📅 Забронировать демо</button>
    <a class="cta ghost" href="<?= $url_orig ?>" target="_blank" rel="noopener" onclick="tapCta('visit_original')">↗ Оригинал</a>
  </div>

  <div class="hint">Для оператора: это mock-лендинг MVP-кандидата #<?= htmlspecialchars((string)$id) ?> · аудитория: <?= htmlspecialchars($aud ?: '—') ?></div>
  <div id="analyticsLog">analytics: …</div>
<?php endif; ?>
</div>
<script>
const API='<?= $API ?>', ID=<?= (int)$id ?>, SID='<?= (int)$id ?>';
function track(ev,extra={}){
  const body=Object.assign({id:ID,event:ev,referrer:document.referrer||'',ua:navigator.userAgent.slice(0,200)},extra);
  return fetch(API+'?action=track',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
    .then(r=>r.json()).then(j=>{
      document.getElementById('analyticsLog').textContent=
        'analytics: '+new Date().toISOString().slice(11,19)+' ['+ev+']'+(j&&j.events!=null?' · всего '+j.events+' событий':'')+'\n→ посмотри также консоль';
      return j;
    }).catch(e=>{document.getElementById('analyticsLog').textContent='analytics error: '+e});
}
// view event при загрузке
track('view');
function tapCta(label){ track('cta_click:'+label); alert('CTA "'+label+'" — событие записано в аналитику.'); }
function runMock(){
  track('demo_start');
  const v=(document.getElementById('mockIn').value||'').trim()||'запрос';
  document.getElementById('mockOut').textContent='✅ Mock-ответ: ты запросил «'+v+'». В MVP здесь будет реальный вызов модели.';
  document.getElementById('mockLabel').innerHTML='<span class="ok">Демо запущено — событие demo_start записано.</span>';
}
</script>
<script defer src="/vibemetrics-consent.js"></script>
</body></html>
