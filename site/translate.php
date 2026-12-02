<?php
declare(strict_types=1);
require __DIR__ . '/auth.php';
aispy_auth_guard();
?><!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI Spy — массовый перевод ленты</title>
<style>
 body{margin:0;background:#0b0f17;color:#e2e8f0;font-family:Inter,system-ui,Segoe UI,sans-serif;font-size:14px}
 .wrap{max-width:1100px;margin:0 auto;padding:32px 20px 60px}
 h1{font-size:26px;margin:0 0 6px;letter-spacing:-.03em}
 .sub{color:#8b98ad;margin:0 0 24px}
 .card{background:#0f1524;border:1px solid #1f2937;border-radius:14px;padding:18px;margin-bottom:18px}
 label{display:block;color:#9fb0c9;font-size:12px;margin:0 0 5px}
 input,select,textarea,button{font:inherit}
 input,select,textarea{background:#0b0f17;color:#e2e8f0;border:1px solid #2b3648;border-radius:9px;padding:9px 11px}
 textarea{width:100%;box-sizing:border-box;min-height:280px;line-height:1.5;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px}
 .row{display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end}
 .row>div{min-width:130px}
 button{margin-top:18px;padding:10px 16px;border:0;border-radius:9px;background:#38bdf8;color:#082f49;font-weight:700;cursor:pointer}
 button.alt{background:#1f2937;color:#cbd5e1}
 .bar{height:8px;background:#1f2937;border-radius:99px;overflow:hidden;margin-top:14px}
 .bar>i{display:block;height:100%;width:0;background:linear-gradient(90deg,#38bdf8,#34d399);transition:width .2s}
 #log{white-space:pre-wrap;color:#9be6b4;font-family:ui-monospace,Menlo,monospace;font-size:12px;margin-top:12px;max-height:220px;overflow:auto}
 table{width:100%;border-collapse:collapse;font-size:12px;margin-top:10px}
 th,td{text-align:left;padding:7px 9px;border-bottom:1px solid #1f2937}
 a{color:#7dd3fc}
</style>
</head>
<body>
<div class="wrap">
 <h1>Массовый перевод описаний ленты</h1>
 <p class="sub">Оператор: <?=htmlspecialchars(aispy_current_user(), ENT_QUOTES, 'UTF-8')?> · источник — короткое описание проекта, описание репозитория или метаданные радара. Перевод сохраняется в <code>service_i18n</code> и показывается в ленте при выборе языка.</p>

 <div class="card">
  <div class="row">
   <div><label for="limit">Проектов</label><input id="limit" type="number" min="1" max="5000" value="500"></div>
   <div><label for="lang">Язык</label><select id="lang">
    <option value="ru">Русский</option><option value="es">Español</option><option value="de">Deutsch</option>
    <option value="fr">Français</option><option value="it">Italiano</option><option value="pt">Português</option>
    <option value="zh">中文</option><option value="ja">日本語</option><option value="ko">한국어</option>
    <option value="tr">Türkçe</option><option value="uk">Українська</option>
   </select></div>
   <div><label for="offset">Offset</label><input id="offset" type="number" min="0" value="0"></div>
   <button id="run">Перевести пачками по 10</button>
   <button id="stats" class="alt">Обновить статистику</button>
  </div>
  <div class="bar"><i id="progress"></i></div>
  <div id="log">Готово к работе.</div>
 </div>

 <div class="card">
  <h2 style="font-size:16px;margin:0 0 10px">Ручной массовый ввод</h2>
  <p class="sub" style="margin-bottom:12px">Загрузите исходники, отредактируйте перевод построчно в формате <code>app_id<TAB>перевод</code> и сохраните. Это перезаписывает машинный перевод для выбранного языка.</p>
  <div class="row">
   <button id="loadManual" class="alt">Загрузить 20 исходников</button>
   <button id="saveManual">Сохранить переводы</button>
  </div>
  <textarea id="manual" spellcheck="false" placeholder="Сначала нажмите «Загрузить 20 исходников»"></textarea>
 </div>

 <div class="card"><h2 style="font-size:16px;margin:0">Статистика</h2><div id="statsBox"></div></div>
</div>
<script>
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function log(s){$('log').textContent+=String(s)+'\n';$('log').scrollTop=$('log').scrollHeight}
async function api(action,params={},post=null){
  const u=new URL('api.php',location.href);u.searchParams.set('action',action);
  for(const[k,v]of Object.entries(params))u.searchParams.set(k,v);
  const r=await fetch(u,post?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(post)}:{});
  const j=await r.json();if(j.error)throw new Error(typeof j.error==='string'?j.error:JSON.stringify(j.error));return j;
}
$('run').onclick=async()=>{
  const limit=Math.min(5000,Math.max(1,+$('limit').value||500)),lang=$('lang').value,start=Math.max(0,+$('offset').value||0);
  $('log').textContent='';let done=0,tries=0;
  while(done<limit&&tries<600){
    const n=Math.min(10,limit-done);
    try{
      const r=await api('translate_feed',{}, {lang,limit:n,offset:start+done});
      done+=r.done||0;$('progress').style.width=Math.round(done/limit*100)+'%';
      log(`offset ${start+done-r.done}: +${r.done} (${done}/${limit}) ${r.errors?.length?'errors='+r.errors.length:''}`);
      if(r.errors?.length)log(JSON.stringify(r.errors.slice(0,2)));
      if((r.done||0)<n){log('Остановлено: источник исчерпан или лимит сервиса перевода.');break}
    }catch(e){log('ОШИБКА: '+e.message);break}
    tries++;
  }
  log('Готово.');await showStats();
};
$('stats').onclick=showStats;
async function showStats(){
  try{const d=await api('translate_stats');$('statsBox').innerHTML=d.data?.length?('<table><tr><th>Язык</th><th>Записей</th><th>Вручную</th><th>Последняя</th></tr>'+d.data.map(r=>`<tr><td>${esc(r.lang)}</td><td>${r.total}</td><td>${r.manual||0}</td><td>${esc(r.last||'')}</td></tr>`).join('')+'</table>'):'<p class="sub">Переводов пока нет.</p>'}catch(e){log('stats: '+e.message)}
}
$('loadManual').onclick=async()=>{
  try{const d=await api('i18n_sources',{lang:$('lang').value,limit:20,offset:Math.max(0,+$('offset').value||0)});
    $('manual').value=(d.data||[]).map(r=>`${r.app_id}\t${r.text}`).join('\n');
    log(`Загружено ${d.data?.length||0} исходников.`);
  }catch(e){log('load: '+e.message)}
};
$('saveManual').onclick=async()=>{
  const items=$('manual').value.split('\n').map(l=>l.trim()).filter(Boolean).map(l=>{
    const i=l.indexOf('\t');return i<0?null:{app_id:+l.slice(0,i),description:l.slice(i+1)};
  }).filter(x=>x&&x.app_id&&x.description);
  try{const r=await api('save_i18n',{}, {lang:$('lang').value,items});log(`Сохранено ${r.saved} переводов.`);await showStats()}
  catch(e){log('save: '+e.message)}
};
showStats();
</script>
</body>
</html>
