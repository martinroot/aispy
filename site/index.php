<?php
declare(strict_types=1);
/* AI Spy — public read-only ecosystem portal. */
?>
<!doctype html>
<html lang="en" data-bs-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI Spy — радар AI-сервисов</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@6.0.0-alpha.1/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-B/GM4XqrwHnWXNOWMbloTmrYXZg10cakYGmpfsR/bbzQ6JAJI4ihuyADKLnBgrCe" crossorigin="anonymous">
<link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js"></script>
<style>
:root{--ink:#eef3ff;--muted:#8b96ad;--panel:#111827;--panel2:#151f30;--line:rgba(180,198,235,.10);--accent:#7c9cff;--mint:#53e0bd;--violet:#b795ff}
*{box-sizing:border-box}body{margin:0;background:#090e17;color:var(--ink);font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;letter-spacing:-.01em}
a{color:inherit}.app-shell{min-height:100vh}.sidebar{position:fixed;inset:0 auto 0 0;width:258px;padding:25px 16px 18px;background:#0c121e;border-right:1px solid var(--line);display:flex;flex-direction:column;z-index:20}.brand{display:flex;align-items:center;gap:12px;padding:0 11px 29px;text-decoration:none}.brand-mark{width:39px;height:39px;border-radius:13px;display:grid;place-items:center;color:#071119;background:linear-gradient(140deg,#68e3ca,#7b9cff);font-size:21px;box-shadow:0 8px 28px #68e3ca2b}.brand-name{font-size:17px;font-weight:800;letter-spacing:.09em}.brand-sub{color:var(--muted);font-size:10px;letter-spacing:.15em;text-transform:uppercase}.nav-caption{padding:14px 12px 7px;color:#63708a;font-size:10px;font-weight:700;letter-spacing:.14em;text-transform:uppercase}.side-link{display:flex;align-items:center;gap:12px;padding:10px 12px;margin:2px 0;border-radius:10px;color:#9ba7bd;text-decoration:none;font-size:13px;transition:.18s}.side-link i{font-size:16px;width:18px;text-align:center}.side-link:hover{background:#172235;color:#eaf0ff}.side-link.active{background:linear-gradient(90deg,#263954,#17283b);color:#d8fff6;box-shadow:inset 2px 0 #60dec1}.side-link .side-count{margin-left:auto;color:#77859d;font-size:11px}.side-bottom{margin-top:auto}.pulse-box{margin:12px 4px 16px;padding:13px;border:1px solid var(--line);border-radius:13px;background:#101b28}.pulse-dot{display:inline-block;width:7px;height:7px;border-radius:50%;background:#55dfb8;box-shadow:0 0 12px #55dfb8;margin-right:7px}.workspace{margin-left:258px;min-height:100vh}.topbar{height:73px;padding:0 clamp(18px,3vw,42px);display:flex;align-items:center;gap:18px;border-bottom:1px solid var(--line);background:#0b111cdd;backdrop-filter:blur(14px);position:sticky;top:0;z-index:10}.search-wrap{position:relative;width:min(500px,55vw)}.search-wrap i{position:absolute;left:13px;top:10px;color:#71809b}.search-wrap input{padding-left:39px!important;background:#111a28!important;border-color:var(--line)!important;color:var(--ink)!important;font-size:13px}.search-wrap input::placeholder{color:#72809a}.content{padding:30px clamp(18px,3vw,42px) 55px;max-width:1600px;margin:auto}.account-link{font-size:12px;color:#9ba7bd;text-decoration:none}.hero-panel{position:relative;overflow:hidden;border:1px solid rgba(147,176,240,.13);border-radius:22px;padding:clamp(23px,3vw,40px);background:radial-gradient(ellipse at 82% 10%,#627eeb33,transparent 40%),radial-gradient(ellipse at 68% 100%,#35d6b526,transparent 37%),linear-gradient(130deg,#172338,#111927 62%,#121b2b)}.hero-panel:after{content:"";position:absolute;width:260px;height:260px;border:1px solid #91a8ff18;border-radius:50%;right:6%;top:6%;box-shadow:0 0 0 28px #91a8ff08,0 0 0 58px #91a8ff05;pointer-events:none}.eyebrow{font-size:10px;letter-spacing:.16em;color:#86dcca;text-transform:uppercase;font-weight:700}.hero-title{font-size:clamp(30px,4vw,50px);line-height:1.06;letter-spacing:-.055em;font-weight:760;max-width:740px;margin:13px 0}.hero-copy{max-width:620px;color:#a9b5c9;line-height:1.65;font-size:14px}.hero-actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:23px}.btn-glow{background:linear-gradient(120deg,#65dfc3,#8aa3ff);color:#09121b;border:0;font-weight:700}.btn-glow:hover{color:#09121b;filter:brightness(1.07)}.btn-quiet{border:1px solid #8594b345;color:#dbe5fb;background:#ffffff05}.btn-quiet:hover{background:#ffffff12;color:white}.hero-stamp{position:relative;z-index:1;align-self:center;text-align:center;min-width:175px}.orbit{width:118px;height:118px;border-radius:50%;margin:auto auto 10px;display:grid;place-items:center;border:1px solid #86e9d65c;background:radial-gradient(circle,#83ead51f,transparent 68%);box-shadow:0 0 48px #75e7d319,inset 0 0 22px #7b9cff12;color:#83ead5;font-size:34px}.surface{background:linear-gradient(145deg,#121b29,#101722);border:1px solid var(--line);border-radius:16px}.section-title{font-size:16px;font-weight:700;letter-spacing:-.02em}.section-note{font-size:11px;color:var(--muted)}.metric{padding:16px 17px}.metric-label{font-size:11px;color:#97a3b8}.metric-value{font-size:24px;font-weight:730;letter-spacing:-.04em;margin-top:5px}.metric-icon{width:35px;height:35px;display:grid;place-items:center;border-radius:11px;background:#7b9cff17;color:#90a9ff}.category-card{height:100%;padding:16px;cursor:pointer;transition:.2s;position:relative;overflow:hidden}.category-card:hover,.project-card:hover{transform:translateY(-3px);border-color:#7c9cff4a;background:#172235}.category-icon{width:38px;height:38px;border-radius:12px;display:grid;place-items:center;font-size:17px;background:#7c9cff16;color:#a9b9ff}.category-count{font-size:20px;font-weight:700}.project-card{padding:16px;height:100%;cursor:pointer;transition:.2s}.project-card-title{font-weight:700;font-size:14px}.project-card p{font-size:12px;line-height:1.55;color:#9ba8bd}.project-meta{font-size:10px;color:#8492aa}.tag{display:inline-flex;border:1px solid var(--line);border-radius:999px;padding:4px 8px;color:#aebbd0;font-size:10px}.chart-wrap{height:235px}.tiny-bar{height:5px;border-radius:9px;background:#202c3e;overflow:hidden}.tiny-bar>i{display:block;height:100%;border-radius:9px;background:linear-gradient(90deg,#55dfbd,#809fff)}.list-row{display:flex;gap:10px;align-items:center;padding:11px 0;border-bottom:1px solid var(--line)}.list-row:last-child{border-bottom:0}.rank-no{font-size:11px;color:#64738c;width:20px}.rank-title{font-size:12px;font-weight:650}.rank-sub{font-size:10px;color:#8290a8}.pulse-label{font-size:11px;color:#97a3b8}.sidebar-mobile{display:none}.table-sticky thead th{position:sticky;top:0;background:#111722;z-index:2}.fav{width:22px;height:22px;border-radius:6px;flex:0 0 auto}.stars{color:#ffc44d;font-size:.95rem;letter-spacing:1px}.trunc-1{display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical;overflow:hidden}.trunc-2{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.svc-card{cursor:pointer;transition:transform .12s ease}.svc-card:hover{transform:translateY(-3px);border-color:#4d7cff}.cover{height:120px;border-radius:.5rem .5rem 0 0;object-fit:cover;width:100%;background:linear-gradient(135deg,#1b2540,#0e1424)}.badge-new{background:#2ecc71}.rank-btn.active{box-shadow:0 0 0 .2rem rgba(77,124,255,.4)}.btn-quiet.active{background:#67dfbe18;border-color:#67dfbe66;color:#7ff0d1}
.spark{display:flex;align-items:flex-end;gap:2px;height:30px}.spark i{flex:1;min-width:2px;border-radius:3px 3px 0 0;background:linear-gradient(180deg,#67dfbe,#7c9cff);opacity:.9}.spark-row{height:30px}.tag-hot{border-color:#67dfbe66;color:#7ff0d1;background:#67dfbe14}.filter-bar{display:grid;grid-template-columns:2fr 1fr 1fr 1fr auto;gap:8px}.model-card{cursor:pointer;transition:transform .12s ease}.model-card:hover{transform:translateY(-3px);border-color:#67dfbe55}@media(max-width:900px){.filter-bar{grid-template-columns:1fr 1fr}}
@media(max-width:900px){.sidebar{width:218px}.workspace{margin-left:218px}.hero-stamp{display:none}}
@media(max-width:700px){.sidebar{transform:translateX(-100%);transition:transform .2s;width:260px;box-shadow:20px 0 60px #0008}.sidebar.open{transform:translateX(0)}.workspace{margin-left:0}.sidebar-mobile{display:inline-flex}.topbar{height:62px;padding:0 15px}.topbar .search-wrap{width:auto;flex:1}.content{padding:20px 15px 40px}.account-name{display:none}.hero-panel{border-radius:17px}.hero-copy{font-size:13px}}
</style>
</head>
<body>
<div class="app-shell">
<aside class="sidebar" id="sidebar">
 <a class="brand" href="#/" aria-label="AI Spy overview"><span class="brand-mark"><i class="bi bi-radar"></i></span><span><span class="brand-name d-block">AI SPY</span><span class="brand-sub">World AI intelligence</span></span></a>
 <div class="nav-caption">Discover</div>
 <a class="side-link" href="#/" data-tab="home"><i class="bi bi-grid-1x2"></i>Overview</a>
 <a class="side-link" href="#/base" data-tab="base"><i class="bi bi-globe2"></i>Project universe<span class="side-count" id="sideTotal">—</span></a>
 <a class="side-link" href="#/categories" data-tab="categories"><i class="bi bi-collection"></i>Categories</a>
 <a class="side-link" href="fresh.php"><i class="bi bi-stars"></i>New launches<span class="side-count">NEW</span></a>
 <a class="side-link" href="projects.php"><i class="bi bi-github"></i>Open source</a>
 <a class="side-link" href="#/discover" data-tab="discover"><i class="bi bi-funnel"></i>Catalog</a>
 <a class="side-link" href="#/models" data-tab="models"><i class="bi bi-cpu"></i>Models</a>
 <a class="side-link" href="#/spikes" data-tab="spikes"><i class="bi bi-lightning-charge"></i>Breakout</a>
 <a class="side-link" href="#/feed" data-tab="feed"><i class="bi bi-clock-history"></i>Feed<span class="side-count">∞</span></a>
 <a class="side-link" href="#/saved" data-tab="saved"><i class="bi bi-star"></i>Saved<span class="side-count" id="favCount"></span></a>
 <div class="nav-caption">Intelligence</div>
 <a class="side-link" href="#/charts" data-tab="charts"><i class="bi bi-graph-up-arrow"></i>Market pulse</a>
 <div class="side-bottom">
  <div class="pulse-box"><div class="pulse-label"><span class="pulse-dot"></span>Public radar</div><div class="section-note mt-2">Read-only · open data signals</div></div>
  <div class="side-link" style="cursor:default"><i class="bi bi-globe2"></i>Open information</div>
 </div>
</aside>
<main class="workspace">
 <header class="topbar">
  <button class="btn btn-sm btn-quiet sidebar-mobile" aria-label="Open navigation" onclick="document.getElementById('sidebar').classList.toggle('open')"><i class="bi bi-list"></i></button>
  <div class="search-wrap"><i class="bi bi-search"></i><input id="globalSearch" class="form-control form-control-sm" placeholder="Search AI products, tools, companies…" onkeydown="if(event.key==='Enter')runGlobalSearch()"></div>
  <span class="ms-auto tag d-none d-sm-inline-flex"><span class="pulse-dot"></span>LIVE RADAR</span>
  <span class="account-link"><i class="bi bi-globe2 me-1"></i>Public portal</span>
 </header>
 <div class="content" id="app"><div class="text-center py-5"><div class="spinner-border text-info"></div></div></div>
</main>
</div>


<script>
const API='api.php';
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmtN=n=>{n=+n||0;return n>=1e15?(n/1e15).toFixed(1)+'Q':n>=1e12?(n/1e12).toFixed(1)+'T':n>=1e9?(n/1e9).toFixed(1)+'B':n>=1e6?(n/1e6).toFixed(1)+'M':n>=1e3?(n/1e3).toFixed(1)+'K':n};
const starsHtml=(n,why,bd)=>{n=+n||0;if(!n)return '<span class="text-secondary">нет оценки</span>';
 let h='';for(let i=1;i<=5;i++)h+=i<=n?'★':'☆';
 let tip=why||'';
 if(bd){try{const b=typeof bd=='string'?JSON.parse(bd):bd;
  tip+='\\n💡 идея '+b.idea+' · сборка '+b.build+' · спрос '+b.demand+' · деньги '+b.money+' · moat '+b.moat;}catch(e){}}
 return `<span class="stars"${tip?` title="${esc(tip)}"`:''}>${h}</span>`};
const dt=s=>s?String(s).slice(0,16).replace('T',' '):'';
const svcUrl=s=>s.main_url||s.origin_url||'';
const fav=s=>s.favicon_url||`https://www.google.com/s2/favicons?domain=${encodeURIComponent((svcUrl(s)||'https://example.com').replace(/^https?:\/\//,'').split('/')[0])}&sz=64`;

const CATS=[
 {id:'dev',name:'Coding & developer tools',icon:'bi-code-slash',desc:'AI coding agents, IDEs, code assistants and developer platforms',keys:['cli-agent','programming-app','ide-extension'],words:['code','coding','developer','programming','ide','software engineer','github copilot','terminal agent']},
 {id:'agents',name:'AI agents & automation',icon:'bi-robot',desc:'Autonomous agents, workflow automation and personal assistants',keys:['personal-agent','cloud-agent'],words:['agent','automation','workflow','orchestrat','autonomous','computer use']},
 {id:'chat',name:'Chat & companions',icon:'bi-chat-heart',desc:'Conversational AI, roleplay, characters and companion apps',keys:['general-chat','roleplay'],words:['chat','companion','character','roleplay','assistant','conversation']},
 {id:'creative',name:'Image, video & audio',icon:'bi-camera-reels',desc:'Generative media tools for images, video, music and voice',keys:['image-gen','video-gen','audio-gen'],words:['image','photo','video','music','audio','voice','avatar','design','creative']},
 {id:'work',name:'Business & productivity',icon:'bi-briefcase',desc:'Writing, legal, customer support and business software',keys:['writing-assistant','legal'],words:['productivity','business','legal','lawyer','writing','document','sales','support','marketing','crm','meeting','email']},
 {id:'research',name:'Search & intelligence',icon:'bi-search',desc:'Research, knowledge discovery, data and search products',keys:[],words:['search','research','knowledge','data','analytics','intelligence','retrieval','rag','monitoring']},
 {id:'learning',name:'Education & learning',icon:'bi-mortarboard',desc:'Tutors, learning assistants and educational products',keys:[],words:['education','learning','tutor','homework','school','course','student','teach']},
 {id:'other',name:'Other AI products',icon:'bi-stars',desc:'Products outside the main radar categories',keys:[],words:[]}
];
function categoryOf(s){let raw=[];try{raw=Array.isArray(s.categories_json)?s.categories_json:JSON.parse(s.categories_json||'[]')}catch(e){}const text=[s.title,s.description,s.origin_url,s.repo_full_name,s.repo_language].filter(Boolean).join(' ').toLowerCase();for(const c of CATS.slice(0,-1))if(c.keys.some(k=>raw.includes(k))||c.words.some(w=>text.includes(w)))return c;return CATS.at(-1)}
let universePromise=null,universeRows=[];
async function getUniverse(){if(!universePromise)universePromise=api('base',{limit:5000,offset:0}).then(d=>{universeRows=d.data||[];const t=document.getElementById('sideTotal');if(t)t.textContent=fmtN(d.total||universeRows.length);return universeRows}).catch(e=>{universePromise=null;throw e});return universePromise}
window.runGlobalSearch=()=>{window.globalQ=document.getElementById('globalSearch')?.value.trim()||'';const already=location.hash==='#/base';location.hash='#/base';if(already)tabBase()};
let metricsPromise=null, modelIndexPromise=null;
const mf=s=>String(s||'').replace(/-\d{8}$/,'').replace(/-\d{4}$/,'');
async function getMetrics(){if(!metricsPromise)metricsPromise=api('metrics',{window:7}).then(d=>{window.metricRows=d.data||[];window.metricDays=d.days||[];return window.metricRows}).catch(e=>{metricsPromise=null;throw e});return metricsPromise}
async function getModelIndex(){if(!modelIndexPromise)modelIndexPromise=api('model_index').then(d=>{window.modelRows=d.data||[];return window.modelRows}).catch(e=>{modelIndexPromise=null;throw e});return modelIndexPromise}
const metricMap=()=>Object.fromEntries((window.metricRows||[]).map(m=>[+m.app_id,m]));
let i18nCache={};
async function getI18n(lang){lang=lang||'en';if(!i18nCache[lang])i18nCache[lang]=api('i18n',{lang}).then(d=>{window.i18nMap=Object.fromEntries((d.data||[]).map(r=>[+r.app_id,r.description]));return window.i18nMap}).catch(e=>{delete i18nCache[lang];throw e});return i18nCache[lang]}
window.i18nMap={};

const FAV_KEY='aispy_favorites';
let favIds=new Set();
try{favIds=new Set(JSON.parse(localStorage.getItem(FAV_KEY)||'[]').map(Number))}catch(e){}
function saveFavIds(){try{localStorage.setItem(FAV_KEY,JSON.stringify([...favIds]))}catch(e){}const c=document.getElementById('favCount');if(c)c.textContent=favIds.size?fmtN(favIds.size):''}
function favButton(s){const on=favIds.has(+s.app_id);return `<button class="btn btn-sm ${on?'btn-warning':'btn-quiet'}" data-fav-id="${s.app_id}" onclick="event.stopPropagation();toggleFav(${s.app_id},this)" title="${on?'Убрать из избранного':'В избранное'}"><i class="bi ${on?'bi-star-fill':'bi-star'}"></i></button>`}
window.toggleFav=(id,btn)=>{const k=+id;if(favIds.has(k))favIds.delete(k);else favIds.add(k);saveFavIds();document.querySelectorAll(`[data-fav-id="${k}"]`).forEach(b=>{b.outerHTML=favButton({app_id:k})});if(location.hash.startsWith('#/saved'))window.renderSaved?.()};
const enrichedRows=()=>universeRows.map(s=>({...s,...(metricMap()[+s.app_id]||{})}));
function sparkline(s){const a=s.spark||[];if(a.length<2)return '<span class="section-note">нет сигнала</span>';const max=Math.max(...a)||1;return `<div class="spark">${a.map(v=>`<i style="height:${Math.max(3,Math.round(v/max*100))}%"></i>`).join('')}</div>`}
function growthBadge(s){const g=+s.growth_pct||0;if(!s.spike_score)return '<span class="tag">no signal</span>';return `<span class="tag${g>=100?' tag-hot':''}">${g>=0?'+':''}${g.toFixed(0)}% / 7d</span>`}
function categoryCard(c,rows){return `<div class="col-12 col-sm-6 col-xl-3"><article class="surface category-card" onclick="location.hash='#/category/${c.id}'"><div class="d-flex justify-content-between align-items-start"><span class="category-icon"><i class="bi ${c.icon}"></i></span><span class="tag">${fmtN(rows.reduce((a,s)=>a+(+s.tokens||0),0))} tok tracked</span></div><div class="category-count mt-3">${fmtN(rows.length)}</div><div class="project-card-title mt-1">${esc(c.name)}</div><div class="section-note mt-2">${esc(c.desc)}</div></article></div>`}
const TAG_LABELS={'cli-agent':'CLI agent','personal-agent':'personal agent','general-chat':'chat assistant','roleplay':'roleplay companion','cloud-agent':'cloud agent','programming-app':'developer tool','game':'AI game','video-gen':'video generator','image-gen':'image generator','audio-gen':'audio tool','native-app-builder':'app builder','ide-extension':'IDE extension','writing-assistant':'writing assistant','creative-writing':'creative writing','legal':'legal assistant'};
function projectDesc(s,models){
  const researched=String(s.researched_description||'').replace(/\s+/g,' ').trim();if(researched)return researched.slice(0,400);
  const tr=window.i18nMap?.[+s.app_id];if(tr)return String(tr).replace(/\s+/g,' ').trim().slice(0,150);
  const raw=String(s.description||s.repo_description||'').replace(/\s+/g,' ').trim();
  if(raw)return raw.slice(0,150);
  let tags=[];try{tags=Array.isArray(s.categories_json)?s.categories_json:JSON.parse(s.categories_json||'[]')}catch(e){}
  const parts=[];
  const names=tags.map(t=>TAG_LABELS[t]||String(t).replace(/-/g,' ')).filter(Boolean);
  if(names.length)parts.push(names.slice(0,2).join(' · '));
  const mods=(models||[]).slice(0,2).map(m=>String(m.family||'').split('/').pop()).filter(Boolean);
  if(mods.length)parts.push('on '+mods.join(' + '));
  let host='';try{host=new URL(svcUrl(s)).hostname.replace(/^www\./,'')}catch(e){}
  if(host)parts.push(host);
  if(+s.reqs>0||+s.tokens>0)parts.push(fmtN(+s.reqs||+s.tokens)+' observed requests');
  if(s.first_seen_at)parts.push('tracked since '+String(s.first_seen_at).slice(0,10));
  return parts.length?parts.join(' · '):'OpenRouter app '+s.app_id+' · first observed '+String(s.first_seen_at||'').slice(0,10);
}
function projectCard(s,rank){const c=categoryOf(s),u=svcUrl(s);let domain='';try{domain=u?new URL(u).hostname:''}catch(e){}return `<div class="col-12 col-md-6 col-xl-4"><article class="surface project-card" onclick="location.hash='#/service/${s.app_id}'"><div class="d-flex align-items-center gap-2"><img src="${esc(fav(s))}" class="fav" onerror="this.style.visibility='hidden'"><div class="project-card-title flex-grow-1">${esc(s.title||'Unnamed project')}</div>${favButton(s)}<span class="rank-no">#${rank||''}</span></div><p class="mt-3 mb-3">${esc(projectDesc(s))}</p><div class="d-flex gap-2 flex-wrap"><span class="tag">${esc(c.name)}</span>${growthBadge(s)}${s.repo_full_name?`<span class="tag"><i class="bi bi-github me-1"></i>${esc(s.repo_full_name)}</span>`:''}</div><div class="spark-row mt-3">${sparkline(s)}</div><div class="d-flex justify-content-between mt-2 project-meta"><span><i class="bi bi-arrow-repeat me-1"></i>${fmtN(s.reqs_7d||s.reqs)} req / 7d</span><span>${fmtN(s.tokens_7d||s.tokens)} tok / 7d</span></div></article></div>`}

async function api(action,params={},post=null){
  const u=new URL(API,location.href);u.searchParams.set('action',action);
  for(const[k,v]of Object.entries(params))u.searchParams.set(k,v);
  const r=await fetch(u,post?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(post)}:{});
  const j=await r.json();if(j.error)throw new Error(typeof j.error==='string'?j.error:(j.error.error||'api error'));return j;
}

/* ---------- Overview + categorized project universe ---------- */
function grouped(rows){const out=Object.fromEntries(CATS.map(c=>[c.id,[]]));for(const s of rows)out[categoryOf(s).id].push(s);return out}
async function tabHome(){const el=document.getElementById('app');el.innerHTML='<div class="text-center py-5"><div class="spinner-border text-info"></div><div class="section-note mt-3">Building the global AI map…</div></div>';const [d,rows,fresh]=await Promise.all([api('stats'),getUniverse(),api('fresh',{days:14,limit:6})]);await getMetrics();
const fast=[...(window.metricRows||[])].sort((a,b)=>b.spike_score-a.spike_score).slice(0,4);
const nameOf=id=>(universeRows.find(s=>+s.app_id===id)?.title||('app '+id)).slice(0,26);const cats=grouped(rows),daily=d.daily||[],last=daily.at(-1)||{},prev=daily.at(-2)||{},trend=prev.tokens?((last.tokens-prev.tokens)/prev.tokens*100):0;const repositories=rows.filter(s=>s.repo_full_name&&s.repo_stars!==null).length;const totalTokens=last.tokens||0;const byId=new Map(rows.map(s=>[+s.app_id,s]));const top=(d.top||[]).slice(0,6).map(x=>({...byId.get(+x.app_id),tokens:x.tokens})).filter(s=>s.app_id);const models=d.models||[];
el.innerHTML=`<section class="hero-panel mb-4"><div class="row align-items-center g-4"><div class="col-lg-8"><div class="eyebrow">Independent AI ecosystem radar · Global signals</div><h1 class="hero-title">See where AI is<br><span style="color:#7fe3ce">actually being built.</span></h1><p class="hero-copy">Discover AI products, follow real usage signals, explore the models behind them and find open-source foundations. One map of a fast-moving ecosystem.</p><div class="hero-actions"><a class="btn btn-glow px-4 py-2" href="#/base">Explore the universe <i class="bi bi-arrow-up-right ms-1"></i></a><a class="btn btn-quiet px-3 py-2" href="fresh.php"><i class="bi bi-stars me-1"></i>Recently launched</a></div><div class="section-note mt-3">Usage is observed through OpenRouter; it is a demand signal, not revenue or a complete market census.</div></div><div class="col-lg-4"><div class="hero-stamp"><div class="orbit"><i class="bi bi-radar"></i></div><div class="fw-bold">A living map of AI</div><div class="section-note mt-1">Signals · products · models · code</div></div></div></div></section>
<div class="row g-3 mb-4"><div class="col-6 col-xl-3"><div class="surface metric"><div class="d-flex justify-content-between"><span class="metric-label">Tracked projects</span><span class="metric-icon"><i class="bi bi-globe2"></i></span></div><div class="metric-value">${fmtN(rows.length)}</div><div class="section-note">observed in the radar database</div></div></div><div class="col-6 col-xl-3"><div class="surface metric"><div class="d-flex justify-content-between"><span class="metric-label">Latest daily token signal</span><span class="metric-icon" style="color:#67dfbe;background:#67dfbe18"><i class="bi bi-lightning-charge"></i></span></div><div class="metric-value">${fmtN(totalTokens)}</div><div class="section-note">${trend>=0?'+':''}${trend.toFixed(1)}% vs previous observed day</div></div></div><div class="col-6 col-xl-3"><div class="surface metric"><div class="d-flex justify-content-between"><span class="metric-label">New in last 14 days</span><span class="metric-icon" style="color:#c0a1ff;background:#b795ff18"><i class="bi bi-stars"></i></span></div><div class="metric-value">${fmtN(fresh.total||0)}</div><div class="section-note">passed the 14-day discovery filter</div></div></div><div class="col-6 col-xl-3"><div class="surface metric"><div class="d-flex justify-content-between"><span class="metric-label">Repositories enriched</span><span class="metric-icon" style="color:#f2bf70;background:#ffc36b18"><i class="bi bi-github"></i></span></div><div class="metric-value">${fmtN(repositories)}</div><div class="section-note">linked source projects with GitHub metadata</div></div></div></div>
<div class="d-flex justify-content-between align-items-end mb-3"><div><div class="section-title">Explore by category</div><div class="section-note mt-1">A practical taxonomy inferred from product descriptions and radar tags</div></div><a href="#/categories" class="small text-decoration-none">All categories <i class="bi bi-arrow-right"></i></a></div><div class="row g-3 mb-4">${CATS.slice(0,7).map(c=>categoryCard(c,cats[c.id])).join('')}</div>
<div class="row g-3"><div class="col-xl-8"><section class="surface p-3 p-lg-4 h-100"><div class="d-flex justify-content-between align-items-start"><div><div class="section-title">Ecosystem activity</div><div class="section-note mt-1">Daily tokens routed through OpenRouter · observed history</div></div><a href="#/charts" class="section-note text-decoration-none">Full analytics →</a></div><div class="chart-wrap mt-3"><canvas id="homeTrend"></canvas></div></section></div><div class="col-xl-4"><section class="surface p-3 p-lg-4 h-100"><div class="section-title">Model pulse</div><div class="section-note mt-1">Models behind tracked activity</div>${models.slice(0,7).map((m,i)=>`<div class="list-row"><span class="rank-no">0${i+1}</span><div class="flex-grow-1 min-w-0"><div class="rank-title text-truncate" style="cursor:pointer" onclick="location.hash='#/model/'+encodeURIComponent(mf(m.model_permaslug))">${esc(mf(m.model_permaslug).split('/').pop())}</div><div class="tiny-bar mt-2"><i style="width:${Math.max(4,Math.round((+m.tokens/(+models[0]?.tokens||1))*100))}%"></i></div></div><span class="rank-sub">${fmtN(m.tokens)}</span></div>`).join('')}</section></div></div>
<div class="row g-3 mt-3"><div class="col-xl-8"><section class="surface p-3 p-lg-4"><div class="d-flex justify-content-between align-items-start"><div><div class="section-title">Token breakout</div><div class="section-note mt-1">Top 7-day gainers · last 14 observed days · indexed to 100</div></div><a href="#/spikes" class="section-note text-decoration-none">All breakouts →</a></div><div class="chart-wrap mt-3"><canvas id="breakoutChart"></canvas></div></section></div><div class="col-xl-4"><section class="surface p-3 p-lg-4 h-100"><div class="section-title">Fastest rising</div>${fast.map((x,i)=>`<div class="list-row"><span class="rank-no">0${i+1}</span><div class="flex-grow-1 min-w-0"><div class="rank-title text-truncate">${esc(nameOf(x.app_id))}</div><div class="tiny-bar mt-2"><i style="width:${Math.max(4,Math.min(100,Math.round((x.growth_pct||0)/2)))}%"></i></div></div><span class="rank-sub">${x.growth_pct>=0?'+':''}${x.growth_pct.toFixed(0)}%</span></div>`).join('')}</section></div></div>
<div class="d-flex justify-content-between align-items-end mt-4 mb-3"><div><div class="section-title">Most active products</div><div class="section-note mt-1">Ranked by cumulative OpenRouter-attributed usage observed by the radar — not company revenue</div></div><a href="#/base" class="small text-decoration-none">Browse all <i class="bi bi-arrow-right"></i></a></div><div class="row g-3">${top.map((s,i)=>projectCard(s,i+1)).join('')}</div><div class="section-note mt-4">Last radar observation: ${esc(dt(last.d||''))} · ${fmtN(rows.length)} projects · categorization is heuristic and can be refined as research grows.</div>`;
new Chart(document.getElementById('homeTrend'),{type:'line',data:{labels:daily.map(x=>x.d),datasets:[{label:'Tokens',data:daily.map(x=>+x.tokens),borderColor:'#67dfbe',backgroundColor:'#67dfbe18',fill:true,tension:.34,pointRadius:2,borderWidth:2}]},options:{maintainAspectRatio:false,plugins:{legend:{display:false},tooltip:{callbacks:{label:c=>fmtN(c.raw)+' tokens'}}},scales:{x:{grid:{display:false},ticks:{color:'#8491a8',maxTicksLimit:8}},y:{grid:{color:'#ffffff0c'},ticks:{color:'#8491a8',callback:v=>fmtN(v)}}}}});
const top3=fast.slice(0,3);
if(top3.length)new Chart(document.getElementById('breakoutChart'),{type:'line',data:{labels:window.metricDays||[],datasets:top3.map((x,i)=>{const mx=Math.max(...x.spark)||1;return{label:nameOf(x.app_id),data:x.spark.map(v=>Math.round(v/mx*100)),borderColor:['#67dfbe','#8aa3ff','#ffc46b'][i],backgroundColor:'transparent',tension:.35,pointRadius:2,borderWidth:2}})},options:{maintainAspectRatio:false,interaction:{mode:'index',intersect:false},plugins:{legend:{labels:{color:'#9ba7bd',boxWidth:10}}},scales:{x:{grid:{display:false},ticks:{color:'#8491a8',maxTicksLimit:7}},y:{grid:{color:'#ffffff0c'},ticks:{color:'#8491a8'}}}}});}
async function tabCategories(){const el=document.getElementById('app');el.innerHTML='<div class="text-center py-5"><div class="spinner-border"></div></div>';const rows=await getUniverse(),cats=grouped(rows);el.innerHTML=`<div class="eyebrow">Explore the landscape</div><h1 class="hero-title" style="font-size:38px">AI categories</h1><p class="hero-copy mb-4">Browse the ecosystem through a clear working taxonomy. Category labels are inferred from project metadata and may overlap or need correction.</p><div class="row g-3">${CATS.map(c=>categoryCard(c,cats[c.id])).join('')}</div>`}
async function tabCategory(slug){const c=CATS.find(x=>x.id===slug)||CATS.at(-1),el=document.getElementById('app');el.innerHTML='<div class="text-center py-5"><div class="spinner-border"></div></div>';const rows=(await getUniverse()).filter(s=>categoryOf(s).id===c.id).sort((a,b)=>(+b.tokens||0)-(+a.tokens||0));el.innerHTML=`<a class="section-note text-decoration-none" href="#/categories"><i class="bi bi-arrow-left"></i> All categories</a><div class="d-flex align-items-center gap-3 mt-3 mb-4"><span class="category-icon" style="width:48px;height:48px;font-size:21px"><i class="bi ${c.icon}"></i></span><div><h1 class="h3 mb-1">${esc(c.name)}</h1><div class="section-note">${esc(c.desc)} · ${fmtN(rows.length)} tracked projects</div></div></div><div class="row g-3">${rows.slice(0,90).map((s,i)=>projectCard(s,i+1)).join('')}</div>`}
let baseState={page:0,sort:'tokens'};const PAGE_SIZE=30;
async function tabBase(){const el=document.getElementById('app');el.innerHTML=`<div class="eyebrow">Global project index</div><h1 class="h2 mt-2">Project universe</h1><p class="hero-copy mb-4">Search products tracked by the radar. Open a project for its usage history, models, research and repository links.</p><div class="surface p-3 mb-3"><div class="row g-2 align-items-center"><div class="col-lg-6"><input id="bq" class="form-control" placeholder="Search name, description, domain…" value="${esc(window.globalQ||'')}" oninput="baseState.page=0;renderBase()"></div><div class="col-6 col-lg-3"><select id="bcat" class="form-select" onchange="baseState.page=0;renderBase()"><option value="">All categories</option>${CATS.map(c=>`<option value="${c.id}">${esc(c.name)}</option>`).join('')}</select></div><div class="col-6 col-lg-3"><select id="bsort" class="form-select" onchange="baseState.page=0;renderBase()"><option value="tokens">Sort: usage</option><option value="recent">Sort: recently seen</option><option value="name">Sort: name</option></select></div></div></div><div class="d-flex justify-content-between align-items-center mb-3"><span class="section-note" id="bCount"></span><button id="bulkBtn" class="btn btn-sm btn-quiet" onclick="bulkResearch(this)"><i class="bi bi-lightning-charge me-1"></i>Research 5</button></div><div id="bGrid" class="row g-3"></div><div class="d-flex justify-content-center align-items-center gap-3 mt-4"><button class="btn btn-sm btn-quiet" onclick="baseState.page=Math.max(0,baseState.page-1);renderBase()">Previous</button><span class="section-note" id="bPage"></span><button class="btn btn-sm btn-quiet" onclick="baseState.page++;renderBase()">Next</button></div>`;await getUniverse();renderBase()}
window.renderBase=()=>{const q=(document.getElementById('bq')?.value||'').toLowerCase(),cat=document.getElementById('bcat')?.value||'',sort=document.getElementById('bsort')?.value||'tokens';let rows=universeRows.filter(s=>(!cat||categoryOf(s).id===cat)&&(!q||[s.title,s.description,s.origin_url,s.repo_full_name].join(' ').toLowerCase().includes(q)));rows.sort((a,b)=>sort==='name'?String(a.title).localeCompare(String(b.title)):sort==='recent'?String(b.last_seen_at||'').localeCompare(String(a.last_seen_at||'')):(+b.tokens||0)-(+a.tokens||0));const total=rows.length,maxPage=Math.max(0,Math.ceil(total/PAGE_SIZE)-1);baseState.page=Math.min(baseState.page,maxPage);const page=rows.slice(baseState.page*PAGE_SIZE,(baseState.page+1)*PAGE_SIZE);document.getElementById('bCount').textContent=`${fmtN(total)} matching projects`;document.getElementById('bPage').textContent=`Page ${baseState.page+1} / ${maxPage+1}`;document.getElementById('bGrid').innerHTML=page.length?page.map((s,i)=>projectCard(s,baseState.page*PAGE_SIZE+i+1)).join(''):'<div class="col-12"><div class="surface p-4 section-note">No matching projects. Try a broader search.</div></div>'};
window.loadBase=()=>renderBase();

window.researchSvc=async(id,btn)=>{
  if(btn){btn.disabled=true;btn.innerHTML='<span class="spinner-border spinner-border-sm"></span>'}
  await runResearch(id);
  if(btn){btn.innerHTML='<i class="bi bi-check2-circle text-success"></i>'}
};
async function runResearch(id){
  const r=await api('doresearch',{}, {id}); // свой конвейер: скрап + deepseek-flash
  if(!r.ok)throw (r.error||'ресёрч не удался');
}
window.bulkResearch=async btn=>{
  btn.disabled=true;
  const orig=btn.innerHTML;
  try{
    let done=0, batch=[];
    // набираем кандидатов: свежие неотресёрченные с первой страницы базы
    const d=await api('base',{q:'',limit:500,offset:0});
    for(const s of (d.data||[])){
      if(!s.researched)batch.push(s.app_id);
      if(batch.length>=5)break;
    }
    if(!batch.length){btn.innerHTML='Новых не найдено';setTimeout(()=>{btn.disabled=false;btn.innerHTML=orig},2500);return}
    for(const id of batch){
      btn.innerHTML=`<span class="spinner-border spinner-border-sm"></span> ${++done}/${batch.length}…`;
      try{await runResearch(id)}catch(e){}
    }
    btn.innerHTML=`✓ Готово: ${done}`;
    loadBase();
  }catch(e){btn.innerHTML='Ошибка: '+esc(String(e).slice(0,50))}
  setTimeout(()=>{btn.disabled=false;btn.innerHTML=orig},3000);
};

/* ---------- Discovery catalog (public, client-side filters) ---------- */
let discState={page:0,size:24};
async function tabDiscover(){
  const el=document.getElementById('app');
  el.innerHTML='<div class="text-center py-5"><div class="spinner-border text-info"></div></div>';
  await Promise.all([getUniverse(),getMetrics()]);
  const models=(window.modelRows||[]); // может быть ещё не загружен — подгрузим
  if(!models.length)await getModelIndex();
  el.innerHTML=`<div class="eyebrow">Discovery catalog</div><h1 class="h2 mt-2">Find something interesting</h1>
  <p class="hero-copy mb-4">Filter ${fmtN(universeRows.length)} tracked products by category, model and 7-day momentum.</p>
  <div class="surface p-3 mb-3"><div class="filter-bar">
    <input id="dq" class="form-control" placeholder="Name, description, domain…" value="${esc(window.globalQ||'')}" oninput="discState.page=0;renderDiscover()">
    <select id="dcat" class="form-select" onchange="discState.page=0;renderDiscover()"><option value="">All categories</option>${CATS.map(c=>`<option value="${c.id}">${esc(c.name)}</option>`).join('')}</select>
    <select id="dmodel" class="form-select" onchange="discState.page=0;renderDiscover()"><option value="">All models</option>${(window.modelRows||[]).slice(0,120).map(m=>`<option value="${esc(m.family)}">${esc(m.family.split('/').pop())} · ${m.apps_count}</option>`).join('')}</select>
    <select id="dsort" class="form-select" onchange="discState.page=0;renderDiscover()"><option value="spike">Sort: breakout</option><option value="tokens">Sort: 7d tokens</option><option value="recent">Sort: recently seen</option><option value="name">Sort: name</option><option value="stars">Sort: GitHub stars</option></select>
    <button class="btn btn-sm btn-quiet" onclick="discState.repo=!discState.repo;this.classList.toggle('active',discState.repo);discState.page=0;renderDiscover()">With repo</button>
  </div></div>
  <div class="d-flex justify-content-between align-items-center mb-3"><span class="section-note" id="dCount"></span><span class="section-note" id="dPage"></span></div>
  <div id="dGrid" class="row g-3"></div>
  <div class="d-flex justify-content-center gap-3 mt-4"><button class="btn btn-sm btn-quiet" onclick="discGo(discState.page-1)">Previous</button><button class="btn btn-sm btn-quiet" onclick="discGo(discState.page+1)">Next</button></div>`;
  renderDiscover();
}
window.discGo=n=>{discState.page=Math.max(0,n);renderDiscover()};
window.renderDiscover=()=>{
  const q=(document.getElementById('dq')?.value||'').toLowerCase();
  const cat=document.getElementById('dcat')?.value||'';
  const model=document.getElementById('dmodel')?.value||'';
  const sort=document.getElementById('dsort')?.value||'spike';
  let rows=enrichedRows();
  if(q)rows=rows.filter(s=>[s.title,s.description,s.origin_url,s.repo_full_name].join(' ').toLowerCase().includes(q));
  if(cat)rows=rows.filter(s=>categoryOf(s).id===cat);
  if(model){const ids=new Set((window.modelRows||[]).find(m=>m.family===model)?.app_ids||[]);rows=rows.filter(s=>ids.has(+s.app_id))}
  if(discState.repo)rows=rows.filter(s=>!!s.repo_full_name);
  rows.sort((a,b)=>sort==='name'?String(a.title).localeCompare(String(b.title))
    :sort==='recent'?String(b.last_seen_at||'').localeCompare(String(a.last_seen_at||''))
    :sort==='stars'?(b.repo_stars||0)-(a.repo_stars||0)
    :sort==='tokens'?(b.tokens_7d||0)-(a.tokens_7d||0)
    :(b.spike_score||0)-(a.spike_score||0));
  const total=rows.length,maxPage=Math.max(0,Math.ceil(total/discState.size)-1);
  discState.page=Math.min(discState.page,maxPage);
  const page=rows.slice(discState.page*discState.size,(discState.page+1)*discState.size);
  document.getElementById('dCount').textContent=`${fmtN(total)} matching projects · anchor ${esc(window.metricDays?.at(-1)||'—')}`;
  document.getElementById('dPage').textContent=`Page ${discState.page+1} / ${maxPage+1}`;
  document.getElementById('dGrid').innerHTML=page.length
    ?page.map((s,i)=>projectCard(s,discState.page*discState.size+i+1)).join('')
    :'<div class="col-12"><div class="surface p-4 section-note">Ничего не найдено — сбросьте фильтры.</div></div>';
};
async function tabModels(){
  const el=document.getElementById('app');
  el.innerHTML='<div class="text-center py-5"><div class="spinner-border text-info"></div></div>';
  await Promise.all([getUniverse(),getModelIndex()]);
  const rows=window.modelRows||[],max=+(rows[0]?.tokens||1);
  el.innerHTML=`<div class="eyebrow">Model landscape</div><h1 class="h2 mt-2">Models</h1>
  <p class="hero-copy mb-4">${fmtN(rows.length)} model families. Click a model to see the applications using it.</p>
  <div class="row g-3">${rows.slice(0,300).map((m,i)=>`<div class="col-12 col-md-6 col-xl-4"><article class="surface p-3 model-card" onclick="location.hash='#/model/'+encodeURIComponent('${esc(m.family)}')"><div class="d-flex align-items-center gap-2"><span class="category-icon"><i class="bi bi-cpu"></i></span><div class="min-w-0"><div class="rank-title text-truncate">${esc(m.family.split('/').pop())}</div><div class="section-note">${esc(m.family.split('/')[0])} · ${m.apps_count} apps</div></div></div><div class="tiny-bar mt-3"><i style="width:${Math.max(4,Math.round(m.tokens/max*100))}%"></i></div><div class="d-flex justify-content-between mt-2 project-meta"><span>${fmtN(m.tokens)} observed tok</span><span>${esc((m.top_app?.title||'').slice(0,24))}</span></div></article></div>`).join('')}</div>`;
}
async function tabModel(family){
  const el=document.getElementById('app');
  el.innerHTML='<div class="text-center py-5"><div class="spinner-border text-info"></div></div>';
  await Promise.all([getUniverse(),getModelIndex(),getMetrics()]);
  const m=(window.modelRows||[]).find(x=>x.family===family);
  if(!m){el.innerHTML=`<div class="surface p-4">Модель не найдена. <a href="#/models">К списку моделей</a></div>`;return}
  const ids=new Set(m.app_ids);
  const apps=enrichedRows().filter(s=>ids.has(+s.app_id)).sort((a,b)=>(b.tokens_7d||0)-(a.tokens_7d||0));
  el.innerHTML=`<a class="section-note text-decoration-none" href="#/models"><i class="bi bi-arrow-left"></i> All models</a>
  <div class="eyebrow mt-3">${esc(m.family.split('/')[0])}</div><h1 class="h2 mt-1">${esc(m.family.split('/').pop())}</h1>
  <p class="hero-copy">${m.apps_count} applications · ${fmtN(m.tokens)} observed tokens · ${fmtN(m.requests)} requests</p>
  <div class="section-note mb-3">${esc(m.sample)} — dated variants are grouped into one family.</div>
  <div class="row g-3">${apps.map((s,i)=>projectCard(s,i+1)).join('')||'<div class="col-12 surface p-4 section-note">Нет приложений с текущим сигналом.</div>'}</div>`;
}

async function tabSpikes(){
  const el=document.getElementById('app');
  el.innerHTML='<div class="text-center py-5"><div class="spinner-border text-info"></div></div>';
  await Promise.all([getUniverse(),getMetrics()]);
  const rows=enrichedRows().filter(s=>s.spike_score).sort((a,b)=>b.spike_score-a.spike_score);
  el.innerHTML=`<div class="eyebrow">Momentum radar</div><h1 class="h2 mt-2">Token breakout</h1>
  <p class="hero-copy mb-4">Fastest 7-day token growth among products with at least 3 observed days in each window. Anchor: ${esc(window.metricDays?.at(-1)||'—')}.</p>
  <div class="row g-3">${rows.slice(0,60).map((s,i)=>projectCard(s,i+1)).join('')}</div>`;
}

/* ---------- Feed: tabs, sort levels, endless scroll ---------- */
let feedState={q:'',tab:'all',sort:'new',all:[],visible:0,loading:false,pending:false},feedTimer=null,feedObserver=null,feedScrollBound=false;
const FEED_SIZE=24;
function feedHash(patch){const u=new URLSearchParams(location.hash.split('?')[1]||'');for(const[k,v]of Object.entries(patch))u.set(k,v);location.hash='#/feed?'+u.toString()}
window.setFeedLang=l=>feedHash({lang:l});
window.setFeedTab=t=>feedHash({tab:t});
window.setFeedSort=s=>feedHash({sort:s});
function appModelMap(){const m=new Map();for(const f of (window.modelRows||[])){for(const id of new Set(f.app_ids||[])){const k=+id;if(!m.has(k))m.set(k,[]);m.get(k).push(f)}}for(const a of m.values())a.sort((x,y)=>(+y.tokens||0)-(+x.tokens||0));return m}
function feedCard(s,models,rank){const c=categoryOf(s),u=svcUrl(s);let domain='';try{domain=u?new URL(u).hostname:''}catch(e){}const when=(s.first_seen_at||'').slice(0,10);return `<div class="col-12 col-md-6 col-xl-4"><article class="surface project-card" onclick="window.serviceBack='#/feed';location.hash='#/service/${s.app_id}'"><div class="d-flex align-items-center gap-2"><img src="${esc(fav(s))}" class="fav" onerror="this.style.visibility='hidden'"><div class="project-card-title flex-grow-1">${esc(s.title||'Unnamed project')}</div>${favButton(s)}<span class="rank-no">#${rank}</span></div><p class="mt-3 mb-3" data-desc-id="${s.app_id}">${esc(projectDesc(s,models))}</p><div class="d-flex gap-2 flex-wrap"><span class="tag"><i class="bi bi-clock me-1"></i>${esc(when)}</span><span class="tag">${esc(c.name)}</span>${(models||[]).slice(0,2).map(m=>`<span class="tag model-tag" title="${esc(m.family)}">${esc(m.family.split('/').pop())}</span>`).join('')}${s.repo_full_name?`<span class="tag"><i class="bi bi-github me-1"></i>${esc(s.repo_full_name)}</span>`:''}</div><div class="d-flex justify-content-between mt-3 project-meta"><span><i class="bi bi-arrow-repeat me-1"></i>${fmtN(s.reqs)} req</span><span>${fmtN(s.tokens)} tok</span></div><div class="mt-3 d-flex justify-content-end"><button class="btn btn-sm btn-quiet${s.research_status==='ok'?' active':''}" data-research-id="${s.app_id}" onclick="event.stopPropagation();researchFeed(${s.app_id},this,this.classList.contains('active'))" title="Исследовать или переисследовать проект"><i class="bi ${s.research_status==='ok'?'bi-check2-circle':'bi-search'} me-1"></i>${s.research_status==='ok'?'Исследовано':'Исследовать'}</button></div></article></div>`}

function markResearched(id,text){const k=+id,row=feedState.all.find(x=>+x.app_id===k);if(row){row.research_status='ok';row.researched_description=text}const p=document.querySelector(`[data-desc-id="${k}"]`);if(p)p.textContent=text;const b=document.querySelector(`button[data-research-id="${k}"]`);if(b){b.innerHTML='<i class="bi bi-check2-circle text-success me-1"></i>Исследовано';b.classList.add('active');b.title=text}}
window.researchFeed=async(id,btn,force=false)=>{
  if(btn){btn.disabled=true;btn.innerHTML='<span class="spinner-border spinner-border-sm"></span>'}
  try{
    const r=await api('feed_research',{},{id,force:force?1:0});
    if(!r.ok)throw new Error(r.error||'исследование не удалось');
    markResearched(id,r.short_description);
    if(btn){btn.disabled=false}
  }catch(e){
    const msg=String(e.message||e||'ошибка');
    if(btn){btn.disabled=false;btn.innerHTML=msg.toLowerCase().includes('вход')?'<i class="bi bi-box-arrow-in-right me-1"></i>Войти':'<i class="bi bi-exclamation-triangle me-1"></i>Повторить';btn.title=msg}
  }
};

window.researchBatch=async()=>{
  const btn=document.getElementById('batchResearch');if(!btn||btn.disabled)return;
  const size=+(document.getElementById('batchSize')?.value||10);
  const todo=feedState.all.filter(s=>!s.research_status).slice(0,size);
  if(!todo.length)return;
  btn.disabled=true;const orig=btn.innerHTML;let done=0,errors=0;
  for(const s of todo){
    try{const r=await api('feed_research',{},{id:s.app_id});if(r.ok&&r.short_description){markResearched(s.app_id,r.short_description);done++}else errors++}
    catch(e){errors++}
    btn.textContent=`${done}/${todo.length} · ошибок ${errors}`;
  }
  btn.textContent=`Готово: ${done}`;btn.disabled=false;
  const un=feedState.all.filter(x=>!x.research_status).length;
  btn.title=`Осталось ${fmtN(un)} неисследованных`;
  if(!un)btn.innerHTML='<i class="bi bi-check2-circle me-1"></i>Все исследованы';
  else setTimeout(()=>{btn.innerHTML=orig;btn.disabled=false},2500);
};
function feedTabsHtml(){const tabs=[['all','All','bi-collection'],['new','Fresh 7d','bi-stars'],['hot','Growing','bi-lightning-charge'],['repo','With repo','bi-github']];return tabs.map(([id,label,icon])=>`<button class="btn btn-sm btn-quiet${feedState.tab===id?' active':''}" onclick="setFeedTab('${id}')"><i class="bi ${icon} me-1"></i>${label}</button>`).join('')}
function feedSortsHtml(){const sorts=[['new','1 · Newest','bi-clock'],['spike','2 · Breakout','bi-graph-up-arrow'],['tokens','3 · Usage','bi-coin'],['stars','4 · Stars','bi-star']];return sorts.map(([id,label,icon])=>`<button class="btn btn-sm btn-quiet${feedState.sort===id?' active':''}" onclick="setFeedSort('${id}')"><i class="bi ${icon} me-1"></i>${label}</button>`).join('')}
function feedRows(){const mm=metricMap(),anchor=window.metricDays?.at(-1)||new Date().toISOString().slice(0,10),since=new Date(Date.parse(anchor)-7*864e5).toISOString().slice(0,10);const rows=feedState.all.filter(s=>{const t=feedState.tab;if(t==='repo')return !!s.repo_full_name;if(t==='hot')return !!mm[+s.app_id]?.spike_score;if(t==='new')return (s.first_seen_at||'').slice(0,10)>=since;return true});rows.sort((a,b)=>{const sort=feedState.sort;if(sort==='spike')return (mm[+b.app_id]?.spike_score||0)-(mm[+a.app_id]?.spike_score||0);if(sort==='tokens')return ((mm[+b.app_id]?.tokens_7d||0)||(+b.tokens||0))-((mm[+a.app_id]?.tokens_7d||0)||(+a.tokens||0));if(sort==='stars')return (+b.repo_stars||0)-(+a.repo_stars||0);return String(b.first_seen_at||'').localeCompare(String(a.first_seen_at||''))});return rows}
function appendFeed(){const grid=document.getElementById('feedGrid');if(!grid)return;const rows=feedRows(),start=feedState.visible,page=rows.slice(start,start+FEED_SIZE);feedState.visible+=page.length;const map=appModelMap();const html=page.length?page.map((s,i)=>feedCard(s,map.get(+s.app_id)||[],start+i+1)).join(''):'<div class="col-12"><div class="surface p-4 section-note">Ничего не найдено — смените вкладку или запрос.</div></div>';grid.insertAdjacentHTML('beforeend',html);const st=document.getElementById('feedStatus');if(st)st.textContent=`${fmtN(feedState.visible)} / ${fmtN(rows.length)} · ${esc(feedState.sort)}`;const btn=document.getElementById('feedMore');if(btn)btn.style.display=feedState.visible>=rows.length?'none':'';const sp=document.querySelector('#feedSentinel .spinner-border');if(sp)sp.style.display=feedState.visible>=rows.length?'none':'';const un=feedState.all.filter(x=>!x.research_status).length,batch=document.getElementById('batchResearch');if(batch){batch.disabled=!un;batch.innerHTML=`<i class="bi bi-lightning-charge me-1"></i>Исследовать пачку (${fmtN(un)} неисследованных)`}}
async function loadFeed(reset=false){if(feedState.loading)return;const grid=document.getElementById('feedGrid');if(!grid)return;if(reset||!feedState.all.length){feedState.loading=true;feedState.visible=0;grid.innerHTML='';try{await Promise.all([getMetrics(),getModelIndex()]);const d=await api('base',{q:feedState.q,limit:20000,offset:0});feedState.all=d.data||[]}catch(e){const st=document.getElementById('feedStatus');if(st)st.textContent='Ошибка загрузки: '+esc(String(e).slice(0,80))}finally{feedState.loading=false;if(feedState.pending){feedState.pending=false;loadFeed()}}}appendFeed()}
function feedMaybeLoad(){const s=document.getElementById('feedSentinel');if(!s||feedState.loading||feedState.visible>=feedRows().length)return;if(s.getBoundingClientRect().top<innerHeight+500)loadFeed()}
function watchFeed(){const s=document.getElementById('feedSentinel');if(!s||!window.IntersectionObserver)return;if(feedObserver)feedObserver.disconnect();feedObserver=new IntersectionObserver(es=>{if(es.some(e=>e.isIntersecting)){if(feedState.loading)feedState.pending=true;else loadFeed()}},{rootMargin:'500px'});feedObserver.observe(s);if(!feedScrollBound){feedScrollBound=true;window.addEventListener('scroll',feedMaybeLoad,{passive:true})}feedMaybeLoad()}
let allBasePromise=null;
async function getAllBase(){if(!allBasePromise)allBasePromise=api('base',{limit:20000,offset:0}).then(d=>d.data||[]).catch(e=>{allBasePromise=null;throw e});return allBasePromise}
window.renderSaved=async()=>{const el=document.getElementById('app');if(!el||!location.hash.startsWith('#/saved'))return;const rows=(await getAllBase()).filter(s=>favIds.has(+s.app_id));el.innerHTML=`<div class="eyebrow">Your picks</div><h1 class="h2 mt-2">Saved projects</h1><p class="hero-copy mb-4">${fmtN(rows.length)} проектов в избранном. Звёздочки хранятся в этом браузере.</p><div id="savedGrid" class="row g-3">${rows.length?rows.map((s,i)=>projectCard(s,i+1)).join(''):'<div class="col-12"><div class="surface p-4 section-note">Пока пусто — нажмите звездочку на карточке в ленте.</div></div>'}</div>`};
async function tabSaved(){const el=document.getElementById('app');el.innerHTML='<div class="text-center py-5"><div class="spinner-border text-info"></div></div>';await window.renderSaved()}
async function tabFeed(){const qp=new URLSearchParams(location.hash.split('?')[1]||'');feedState.tab=['all','new','hot','repo'].includes(qp.get('tab'))?qp.get('tab'):'all';feedState.sort=['new','spike','tokens','stars'].includes(qp.get('sort'))?qp.get('sort'):'new';const lang=['en','ru','es','de','fr','it','pt','zh','ja','ko','tr','uk'].includes(qp.get('lang'))?qp.get('lang'):'en';const el=document.getElementById('app');el.innerHTML='<div class="text-center py-5"><div class="spinner-border text-info"></div></div>';await getI18n(lang);el.innerHTML=`<div class="eyebrow">Endless discovery</div><h1 class="h2 mt-2">New projects feed</h1><p class="hero-copy mb-4">Tabs and numbered sort levels above switch the feed without leaving the page. Scroll for more.</p><div class="btn-group btn-group-sm mb-3" role="group">${feedTabsHtml()}</div><div class="d-flex gap-2 mb-3 flex-wrap">${feedSortsHtml()}</div><div class="surface p-3 mb-3"><div class="d-flex gap-2 flex-wrap align-items-center mb-2"><select id="feedLang" class="form-select form-select-sm w-auto" onchange="setFeedLang(this.value)">${['en','ru','es','de','fr','it','pt','zh','ja','ko','tr','uk'].map(x=>`<option value="${x}"${x===lang?' selected':''}>${x.toUpperCase()}</option>`).join('')}</select><span class="section-note">Description language · <a href="translate.php" target="_blank">mass translation (operator)</a></span></div><input id="fq" class="form-control" placeholder="Filter by name, description or domain…" value="${esc(feedState.q||'')}" oninput="clearTimeout(feedTimer);feedTimer=setTimeout(()=>{feedState.q=this.value.trim();loadFeed(true)},300)"></div><div class="d-flex justify-content-between mb-3 flex-wrap gap-2"><span class="section-note" id="feedStatus"></span><div class="d-flex gap-2 align-items-center"><select id="batchSize" class="form-select form-select-sm w-auto"><option value="10" selected>10</option><option value="20">20</option><option value="50">50</option></select><button id="batchResearch" class="btn btn-sm btn-quiet" onclick="researchBatch()"><i class="bi bi-lightning-charge me-1"></i>Исследовать пачку</button><button id="feedMore" class="btn btn-sm btn-quiet" onclick="loadFeed()">Load more</button></div></div><div id="feedGrid" class="row g-3"></div><div id="feedSentinel" class="text-center py-4"><span class="spinner-border spinner-border-sm text-info"></span></div>`;await loadFeed(true);watchFeed()}


/* ---------- Исследованные (очередь оператора) ---------- */
let resState={view:'pending',sort:'stars',dir:'desc',offset:0,limit:500,total:0};
async function tabResearched(){
  const el=document.getElementById('app');
  el.innerHTML=`
  <div id="resCounts" class="d-flex flex-wrap gap-2 mb-2"></div>
  <div class="d-flex flex-wrap gap-2 mb-3 align-items-center">
    <div class="btn-group" id="viewBtns">
      <button class="btn btn-sm btn-outline-info" data-v="pending" onclick="setView('pending')">На разбор</button>
      <button class="btn btn-sm btn-outline-info" data-v="top300" onclick="setView('top300')">ТОП-300</button>
      <button class="btn btn-sm btn-outline-info" data-v="needai" onclick="setView('needai')">Ждут AI</button>
      <button class="btn btn-sm btn-outline-info" data-v="done" onclick="setView('done')">Разобрано</button>
      <button class="btn btn-sm btn-outline-info" data-v="hidden" onclick="setView('hidden')">Скрытые</button>
    </div>
    <label class="form-check form-check-inline ms-1 small" title="только помеченные как ТОП (is_best)">
      <input class="form-check-input" type="checkbox" id="topChk" onchange="topFilter(this)"> <span class="text-secondary">ТОП-300</span>
    </label>
    <input id="rq" class="form-control form-control-sm w-auto" placeholder="поиск…" onkeydown="if(event.key=='Enter')loadRes(true)">
    <button class="btn btn-sm btn-outline-info" onclick="loadRes(true)">Найти</button>
    <button class="btn btn-sm btn-outline-success ms-auto" title="CSV нужных полей" onclick="exportView('csv')"><i class="bi bi-filetype-csv"></i> CSV</button>
    <button class="btn btn-sm btn-outline-success" title="JSON нужных полей" onclick="exportView('json')"><i class="bi bi-filetype-json"></i> JSON</button>
    <button id="rankBtn" class="btn btn-sm btn-warning" onclick="aiRank(this)"><i class="bi bi-stars"></i> AI-ранжирование</button>
  </div>
  <div id="rList"></div>
  <div class="d-flex flex-wrap justify-content-center align-items-center gap-3 mt-3">
    <span id="rProgress" class="small text-secondary"></span>
    <button id="rMore" class="btn btn-outline-info btn-sm" style="display:none" onclick="loadRes(false)">Показать ещё 500</button>
  </div>`;
  loadRes();
}
window.setView=v=>{resState.view=v;loadRes(true)};
window.loadRes=async(reset=true)=>{
  if(reset)resState.offset=0;
  document.querySelectorAll('#viewBtns button').forEach(b=>b.classList.toggle('active',b.dataset.v===resState.view));
  const d=await api('researched',{view:resState.view,sort:resState.sort,dir:resState.dir,q:document.getElementById('rq')?.value||'',limit:resState.limit,offset:resState.offset});
  resState.total=+d.total||0;
  const pageOffset=resState.offset;
  resState.offset+=((d.data||[]).length);
  const more=document.getElementById('rMore');
  if(more)more.style.display=resState.offset<resState.total?'':'none';
  const progress=document.getElementById('rProgress');
  if(progress)progress.textContent=`Показано ${resState.offset} из ${resState.total} в выбранном списке`;
  const c=d.counts||{};
  document.getElementById('resCounts').innerHTML=`
   <span class="badge text-bg-info">на разбор: ${c.pending??'-'}</span>
   <span class="badge text-bg-secondary">ждут AI: ${c.needai??'-'}</span>
   <span class="badge text-bg-success">разобрано: ${c.done??'-'}</span>
   <span class="badge text-bg-dark">скрыто: ${c.hidden??'-'}</span>
   <span class="badge text-bg-warning text-dark" id="pipeBadge">пайплайн —</span>
   <span class="text-secondary small ms-2">конвейер: AI-ранжирование → твоя оценка ⭐ или скрыть → каталог</span>`;
  const rows=d.data||[];
  const tableHtml=rows.length?`<div class="table-responsive"><table class="table table-hover table-sticky align-middle">
   <thead><tr><th>Сервис</th><th>Источник</th><th>Обнаружен</th><th>Главная фишка</th><th>AI ⭐</th><th>Оценки<br><span class="small fw-normal">отб / ⭐ / монет</span></th><th>Пайплайн<br><span class="small fw-normal">10-max · ≤2 val · ≤1 mvp</span></th><th>Окно: зап/токен</th><th>Цена</th><th>Уверен.</th><th>Монетизация</th><th></th></tr></thead>
   <tbody id="rRows">${rows.map(s=>`
    <tr id="row-${s.app_id}">
     <td style="cursor:pointer" onclick="location.hash='#/service/${s.app_id}'"><div class="d-flex align-items-center gap-2"><img src="${esc(fav(s))}" class="fav" onerror="this.style.visibility='hidden'"><b>${esc(s.title)}</b></div></td>
     <td class="small" style="max-width:180px">${(()=>{const src=(s.sources&&s.sources.length?s.sources[0]:(s.origin_url||''));return src?`<a href="${esc(src)}" target="_blank" onclick="event.stopPropagation()" class="trunc-1 d-inline-block" style="max-width:170px" title="${esc(src)}">${esc(src.replace(/^https?:\/\//,'').slice(0,30))}</a>`:'—'})()}</td>
     <td class="small text-secondary">${dt(s.researched_at||s.first_seen_at)}</td>
     <td style="cursor:pointer;max-width:300px" onclick="location.hash='#/service/${s.app_id}'">${esc(s.main_feature||'—')}</td>
     <td style="cursor:pointer" onclick="location.hash='#/service/${s.app_id}'">${starsHtml(s.aistar, s.aistar_why, s.aistar_breakdown)}</td>
     <td class="evals-cell" data-id="${s.app_id}">
           <span class="d-inline-flex align-items-center gap-1" title="в отборе (selection_flag)"><input type="checkbox" class="ev-sel" data-id="${s.app_id}" ${+s.selection_flag?'checked':''} onchange="evalsSave(${s.app_id})"></span>
           ${evalStars(s.app_id, +s.operator_rating||0)}
           <input type="number" min="0" max="100" step="5" class="ev-mon form-control form-control-sm w-auto d-inline" style="width:60px" data-id="${s.app_id}" value="${s.monetization_score??''}" title="оценка монетизации 0–100" onchange="evalsSave(${s.app_id})">
         </td>
         <td class="pipe-cell" data-id="${s.app_id}">
           <select class="form-select form-select-sm w-auto d-inline" data-id="${s.app_id}" title="статус в пайплайне (жёсткие лимиты: ≤10 всего, ≤2 validation, ≤1 mvp)" onchange="pipeSave(${s.app_id}, this.value)">
             ${['','inbox','validation','mvp'].map(st=>`<option value="${st}" ${(s.pipeline_status||'')===st?'selected':''}>${st?st:'—'}</option>`).join('')}
           </select>
         </td>
     <td class="small">${fmtN(s.reqs)} / ${fmtN(s.tokens)}</td>
     <td>${s.has_price?'<span class="badge text-bg-success">да</span>':'<span class="badge text-bg-secondary">нет</span>'}</td>
     <td class="small">${s.confidence!=null?`${s.confidence}%`:''}</td>
     <td class="trunc-1 small" style="max-width:160px">${esc(s.monetization||'—')}</td>
     <td><button class="btn btn-sm btn-outline-secondary" title="${s.hidden?'вернуть':'скрыть'}" onclick="hideSvc(${s.app_id}, ${s.hidden?0:1})"><i class="bi ${s.hidden?'bi-eye':'bi-eye-slash'}"></i></button></td>
    </tr>`).join('')}</tbody></table></div>`
   :`<div class="alert alert-secondary">Пусто в этой категории.</div>`;
  if(reset||pageOffset===0){
    document.getElementById('rList').innerHTML=tableHtml;
  }else if(rows.length){
    const tmp=document.createElement('div'); tmp.innerHTML=tableHtml;
    const nextRows=tmp.querySelector('#rRows')?.innerHTML||'';
    document.getElementById('rRows')?.insertAdjacentHTML('beforeend',nextRows);
  }
};
window.opWidget=(id,n)=>{n=+n||0;let h=`<span class="opw" data-id="${id}">`;
 for(let i=1;i<=5;i++)h+=`<i class="bi ${i<=n?'bi-star-fill text-warning':'bi-star text-secondary'}" style="cursor:pointer;font-size:1.05em" title="оценка оператора: ${i}" onclick="event.stopPropagation();opRate(${id},${i},${n===i?0:i})"></i> `;
return h+`</span>`};
// операторский рейтинг ⭐1–5 (services.operator_rating) — отдельно от «в отборе» и монетизации
window.evalStars=(id,n)=>{n=+n||0;let h=`<span class="evos" data-id="${id}" data-n="${n}" title="операторский рейтинг ⭐1–5">`;
 for(let i=1;i<=5;i++)h+=`<i class="bi ${i<=n?'bi-star-fill text-warning':'bi-star text-secondary'}" style="cursor:pointer;font-size:1.05em" onclick="event.stopPropagation();evalsSave(${id},${i},${n===i?0:i})"></i>`;
 return h+`</span>`};
// сохранение трёх раздельных оценок одним действием (stars/mon опциональны: читаются из DOM)
window.evalsSave=async(id,stars,mon)=>{
  try{
    const ro=document.querySelector(`.evos[data-id="${id}"]`);
    const sel=document.querySelector(`.ev-sel[data-id="${id}"]`)?.checked?1:0;
    let starsV = typeof stars==='number' ? stars : (ro?parseInt(ro.dataset.n||0,10):0);
    const monEl=document.querySelector(`.ev-mon[data-id="${id}"]`);
    let monV = typeof mon==='number' ? mon : (monEl?monEl.value:'');
    if(monV===''||monV===null){monV=''}
    if(typeof stars==='number'){starsV = stars; if(ro)ro.outerHTML=evalStars(id,starsV)}
    await api('evals',{}, {id, selection:String(sel), rating:String(starsV||''), monetization:String(monV)});
  }catch(e){alert('Ошибка оценки: '+String(e).slice(0,60))}
};
// статус идеи в пайплайне оператора (Э2.3): жёсткие лимиты решает сервер (≤10 всего, ≤2 validation, ≤1 mvp)
window.pipeSave=async(id,status)=>{
  const sel=document.querySelector(`.pipe-cell[data-id="${id}"] select`);
  const prev=sel.dataset.prev??'';
  if(status===prev) return;
  try{
    const r=await api('pipe',{}, {id, status});
    sel.dataset.prev=status || '';
    if(r&&r.counts) updatePipeBadge(r.counts);
  }catch(e){
    // лимит отклонён сервером — вернуть прежний статус в селекте
    if(sel && prev) sel.value=prev; else sel.value='';
    alert('Пайплайн: '+String(e).slice(0,80));
  }
};
// счётчик пайплайна в шапке/подписи (обновляется после каждого pipeSave)
window.updatePipeBadge=(counts)=>{
  const t=document.getElementById('pipeBadge');
  if(t) t.textContent=`${(counts.inbox||0)+(counts.validation||0)+(counts.mvp||0)}/10 · вал ${counts.validation||0}/2 · mvp ${counts.mvp||0}/1`;
};
// план теста (Э3.2): pre-registration перед трафиком — baseline/аудитория/выборка/цена/порог/дата
const tpLabel={baseline:'Baseline (исходная метрика)',audience:'Аудитория',sample_size:'Выборка (N)',
  price:'Цена',success_threshold:'Порог успеха',decision_date:'Дата решения'};
const tpPh={baseline:'напр. CTR 2%, 100 контактов/мес',audience:'напр. SMB, ИТ-команды до 100 чел',
  sample_size:'напр. 300 посетителей / 20 контактов',price:'напр. 19$/мес',success_threshold:'напр. ≥3% CVR или ≥5 платящих',
  decision_date:'напр. 2026-11-05'};
window.tpComplete=s=>{const p=s.test_plan||{};return ['baseline','audience','sample_size','price','success_threshold','decision_date']
  .every(k=>p[k]&&String(p[k]).trim()!=='')};
window.tpSave=async id=>{
  const inp=document.querySelectorAll(`.tp-in[data-id="${id}"]`);
  const body={id}, tp={};
  inp.forEach(i=>{body[i.dataset.k]=i.value.trim(); tp[i.dataset.k]=body[i.dataset.k]});
  const msg=document.getElementById('tpMsg'+id);
  try{
    await api('testplan',{}, body);
    const full=Object.values(tp).every(v=>v!=='');
    const b=document.getElementById('tpBadge');
    if(b){b.className='badge '+(full?'text-bg-success':'text-bg-warning text-dark');b.style.fontWeight=full?'':'700';b.textContent=full?'✓ план заполнен':'⚠ заполни до трафика'}
    if(msg){msg.textContent=full?'Plan сохранён ✓':'План сохранён (не хватает полей до трафика)';msg.className='small text-success'}
  }catch(e){if(msg){msg.textContent='Ошибка: '+String(e).slice(0,50);msg.className='small text-danger'}}
};
// пороги теста (Э3.3): считаются сервером по событиям landing_events (100 визитов ИЛИ 20 контактов; сильно = 3 оплаты/депозита или 5 пилотов)
window.threshLoad=async id=>{
  const box=document.getElementById('testThresh'+id);
  if(!box) return;
  box.innerHTML='<span class="text-secondary small">пересчёт…</span>';
  try{
    const r=await api('teststatus',{id});
    const t=r.thresholds||{};
    const bar=(a,b)=>`<div class="d-flex align-items-center gap-2 small"><div class="flex-grow-1"><div class="progress" style="height:8px"><div class="progress-bar ${a>=b?'bg-success':'bg-warning'}" style="width:${Math.min(100,Math.round(a/b*100))}%"></div></div></div><span class="text-secondary" style="white-space:nowrap">${a}/${b}</span></div>`;
    let verdict;
    if(t.strong) verdict='<span class="badge text-bg-success">СИЛЬНО ✓ (3+ оплаты/депозита или 5+ пилотов)</span>';
    else if(t.passed) verdict='<span class="badge text-bg-info">порог достигнут (100 визитов ИЛИ 20 контактов) — к strong-оценке</span>';
    else verdict=`<span class="badge text-bg-warning text-dark">ещё не порог · смен оффера/канала: ${t.offer_channel_swaps||0} (без порога за 72ч → 1 смена, затем kill/park)</span>`;
    box.innerHTML=`
      <div class="small mb-1">${verdict}</div>
      <div class="small text-secondary mb-1">100 целевых визитов ИЛИ 20 контактов · «сильно» = 3 оплаты/депозита или 5 пилотов (с датой и бюджетом: ${t.pilots_with_budget_date||0})</div>
      <div class="row g-2"><div class="col-md-4"><span class="small">Визиты</span>${bar(t.visits,t.visits_target)}</div>
      <div class="col-md-4"><span class="small">Контакты</span>${bar(t.contacts,t.contacts_target)}</div></div>
      <div class="row g-2 mt-1"><div class="col-md-4"><span class="small">Оплаты/депозиты</span>${bar(t.payments,t.payments_strong)}</div>
      <div class="col-md-4"><span class="small">Пилоты</span>${bar(t.pilots,t.pilots_strong)}</div></div>`;
  }catch(e){box.innerHTML=`<span class="small text-danger">Ошибка: ${esc(String(e).slice(0,60))}</span>`}
};
// журналировать простое событие (контакт/оплата/депозит)
window.logEv=async(id,ev)=>{
  const msg=document.getElementById('evMsg'+id);
  try{const r=await api('track',{}, {id,event:ev});if(msg){msg.textContent=`✓ ${ev} записано`;msg.className='small text-success'}threshLoad(id)}
  catch(e){if(msg){msg.textContent='Ошибка: '+String(e).slice(0,50);msg.className='small text-danger'}}
};
// пилот с бюджетом: просим сумму и дату, логируем pilot:budget=<сумма>
window.logPilot=async id=>{
  const b=prompt('Бюджет пилота (сумма):'); if(b===null||b==='') return;
  const msg=document.getElementById('evMsg'+id);
  try{const r=await api('track',{}, {id,event:`pilot:budget=${b.trim()}`});if(msg){msg.textContent=`✓ пилот записан (бюджет ${b.trim()})`;msg.className='small text-success'}threshLoad(id)}
  catch(e){if(msg){msg.textContent='Ошибка: '+String(e).slice(0,50);msg.className='small text-danger'}}
};

window.opRate=async(id,stars)=>{
  await api('oprate',{}, {id, stars});
  // обновляем все виджеты этого сервиса на странице (очередь, каталог, карточка)
  document.querySelectorAll(`.opw[data-id="${id}"]`).forEach(sp=>sp.outerHTML=opWidget(id,stars));
  const row=document.getElementById('row-'+id);
  if(row&&location.hash.startsWith('#/researched'))row.remove();
  if(location.hash.startsWith('#/researched')&&document.getElementById('rList'))loadRes();
  else if(location.hash.startsWith('#/catalog'))loadCat(document.getElementById('cGrid')?.dataset.sort||'stars');
};
window.hideSvc=async(id,hidden)=>{
  await api('hide',{}, {id, hidden});
  const row=document.getElementById('row-'+id); if(row)row.remove();
  if(document.getElementById('rList'))loadRes();
  else if(location.hash.startsWith('#/service/'))tabService(id); // обновить кнопку
};
// явный фильтр «ТОП-300»: переключает вью на top300 и обратно
window.topFilter=chk=>{
  if(chk.checked){ resState._prevView=resState.view; resState.view='top300'; }
  else resState.view=resState._prevView||'pending';
  loadRes(true);
};
// выгрузка нужных полей текущего вью в CSV или JSON
window.exportView=async fmt=>{
  const btn=event?.target;
  if(btn){btn.disabled=true;const o=btn.innerHTML;btn.innerHTML='<span class="spinner-border spinner-border-sm"></span>'}
  try{
    const d=await api('export',{view:resState.view==='catalog'?'catalog':resState.view});
    const rows=d.data||[];
    if(fmt==='json'){
      const blob=new Blob([JSON.stringify(rows,null,2)],{type:'application/json'});
      download(blob,`aispy_${resState.view}_${Date.now()}.json`);
    }else{
      const keys=['title','origin_url','source_url','main_feature','monetization','replicability',
                  'has_price','confidence','aistar','aistar_why','tokens','reqs','researched_at','model','is_best','op_stars'];
      const escCsv=v=>{v=v==null?'':String(v);return /[;"\n]/.test(v)?'"'+v.replace(/"/g,'""')+'"':v};
      const lines=[keys.join(';'),...rows.map(r=>keys.map(k=>escCsv(r[k])).join(';'))];
      const blob=new Blob(['\ufeff'+lines.join('\r\n')],{type:'text/csv;charset=utf-8'});
      download(blob,`aispy_${resState.view}_${Date.now()}.csv`);
    }
  }catch(e){alert('Ошибка выгрузки: '+String(e).slice(0,80))}
  if(btn){btn.disabled=false;btn.innerHTML=o}
};
function download(blob,name){const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},500)}
window.aiRank=async btn=>{
  btn.disabled=true;btn.classList.add('active');
  const label=t=>btn.innerHTML=t;
  const LIMIT=6; // жёсткий лимит: один явный клик = один батч до 6, без автопрокрутки
  try{
    label=`<span class="spinner-border spinner-border-sm"></span> Ранжирую до ${LIMIT}…`;
    const r=await api('rank',{},{limit:LIMIT}); // один явный батч
    label=`<i class="bi bi-stars"></i> Готово: ${r.ranked||0}`;
    if(window.loadRes)loadRes();
  }catch(e){label='<i class="bi bi-exclamation-triangle"></i> '+esc(String(e).slice(0,60))}
  setTimeout(()=>{btn.disabled=false;btn.innerHTML='<i class="bi bi-stars"></i> AI-ранжирование (⭐1–5, лимит 6)';btn.classList.remove('active')},2500);
};

/* ---------- Каталог (по операторским звёздам) ---------- */
async function tabCatalog(){
  const el=document.getElementById('app');
  el.innerHTML=`
  <div class="d-flex gap-2 mb-3 align-items-center">
   <select class="form-select w-auto" onchange="loadCat(this.value)">
    <option value="stars">Сортировка: ⭐ оператора</option><option value="tokens">Токены</option><option value="date">Дата</option></select>
   <span class="text-secondary small" id="cCount"></span>
   <span class="ms-auto text-secondary small">Разобранные тобой проекты — скрытые не показываются</span>
  </div><div id="cGrid" class="row row-cols-1 row-cols-sm-2 row-cols-lg-3 g-3" data-sort="stars"></div>`;
  loadCat('stars');
}
window.loadCat=async sort=>{
  document.getElementById('cGrid').dataset.sort=sort;
  const d=await api('catalog',{sort});
  document.getElementById('cCount').textContent=`${d.total??(d.data||[]).length} в каталоге`;
  document.getElementById('cGrid').innerHTML=(d.data||[]).map(s=>{
    const u=svcUrl(s);
    return `<div class="col"><div class="card svc-card h-100" onclick="location.hash='#/service/${s.app_id}'">
     <img class="cover" src="${esc(s.favicon_url||fav(s))}" onerror="this.src='https://via.placeholder.com/400x120/1b2540/4d7cff?text=AI+Spy'">
     <div class="card-body">
      <div class="d-flex align-items-center gap-2 mb-1"><img src="${esc(fav(s))}" class="fav" onerror="this.style.visibility='hidden'"><b>${esc(s.title)}</b>
       ${u?`<a href="${esc(u)}" target="_blank" onclick="event.stopPropagation()" class="ms-auto"><i class="bi bi-box-arrow-up-right"></i></a>`:''}</div>
      <div class="d-flex align-items-center gap-3">
       <span title="операторская оценка">${opWidget(s.app_id, s.op_stars)}</span>
       <span class="small text-secondary">AI: ${starsHtml(s.aistar, s.aistar_why, s.aistar_breakdown)}</span>
      </div>
      <div class="small text-secondary trunc-2 mt-2">${esc(s.main_feature||s.description||'')}</div>
     </div>
     <div class="card-footer bg-transparent d-flex justify-content-between align-items-center">
      <span class="small text-secondary">${dt(s.researched_at)}</span>
      <span class="btn btn-sm btn-outline-info">Подробнее <i class="bi bi-arrow-right"></i></span>
     </div></div></div>`}).join('');
};

/* ---------- Графики ---------- */
async function tabCharts(){
  const el=document.getElementById('app');
  el.innerHTML=`<div class="text-center py-5"><div class="spinner-border text-info"></div></div>`;
  const d=await api('stats');
  el.innerHTML=`
  <div class="row g-3 mb-3">
   ${[['Tracked projects',d.totals.services,'text-info'],['Models in activity',d.models.length,'text-success'],['History days',d.daily.length,'text-warning']].map(x=>`
    <div class="col-md-4"><div class="card text-center"><div class="card-body">
     <div class="h3 ${x[2]}">${fmtN(x[1])}</div><div class="text-secondary">${x[0]}</div></div></div></div>`).join('')}
  </div>
  <div class="card mb-3"><div class="card-body"><h5 class="card-title">Токены по дням (весь радар)</h5><canvas id="chDaily" height="90"></canvas></div></div>
  <div class="row g-3">
   <div class="col-lg-6"><div class="card h-100"><div class="card-body"><h5 class="card-title">Топ-10 сервисов по токенам</h5><canvas id="chTop" height="180"></canvas></div></div></div>
   <div class="col-lg-6"><div class="card h-100"><div class="card-body"><h5 class="card-title">Модели по токенам</h5><canvas id="chModels" height="180"></canvas></div></div></div>
  </div>`;
  new Chart(chDaily,{type:'line',data:{labels:d.daily.map(x=>x.d),
    datasets:[{label:'токены',data:d.daily.map(x=>+x.tokens),borderColor:'#4d7cff',tension:.3,pointRadius:2},
              {label:'запросы',data:d.daily.map(x=>+x.reqs),borderColor:'#2ecc71',tension:.3,pointRadius:2,yAxisID:'y1'}]},
    options:{scales:{y:{ticks:{callback:v=>fmtN(v)}},y1:{position:'right',grid:{display:false}}}}});
  new Chart(chTop,{type:'bar',data:{labels:d.top.map(x=>x.title.slice(0,24)),
    datasets:[{data:d.top.map(x=>+x.tokens),backgroundColor:'#4d7cff'}]},
    options:{indexAxis:'y',plugins:{legend:{display:false}},scales:{x:{ticks:{callback:v=>fmtN(v)}}}}});
  new Chart(chModels,{type:'doughnut',data:{labels:d.models.map(x=>x.model_permaslug.split('/').pop().slice(0,18)),
    datasets:[{data:d.models.map(x=>+x.tokens),backgroundColor:['#4d7cff','#2ecc71','#ffc44d','#e74c3c','#9b59b6','#1abc9c','#e67e22','#3498db','#f1c40f','#16a085','#8e44ad','#d35400']}]},
    options:{plugins:{legend:{position:'right',labels:{boxWidth:12}}}}});
}

/* ---------- Детальная страница ---------- */
// ссылка на источник факта: приоритет sources → origin_url → main_url
const factSrc=s=>{const x=(s.sources&&s.sources.length?s.sources[0]:null)||s.origin_url||s.main_url||'';return x?`<a href="${esc(x)}" target="_blank" class="text-break">${esc(x)}</a>`:'—'};
// кто платит — берём из текста монетизации (в БД отдельного поля нет)
const PAY_HINT='';
// частота боли: структурированного поля нет, даём прокси по сигналу потребления (обращения/токены)
const PAIN_FREQ=s=>{
  const obs=(s.observations||[]).filter(o=>+o.total_tokens>0);
  const reqs=obs.reduce((a,o)=>a+(+o.total_requests||0),0), tok=obs.reduce((a,o)=>a+(+o.total_tokens||0),0);
  return `— (поле не хранится; прокси-сигнал обращения: ${fmtN(reqs)} req · ${fmtN(tok)} tok)`;
};
// извлечение цен из текста монетизации (если есть числа с валютой) — иначе честно «не указаны»
const PRICED=s=>{
  const m=s.monetization||'';
  const hits=m.match(/[0-9][0-9\s.,]*(?:\s?(?:USD|EUR|₽|руб|сом|zł|zl|UZS|\$|€|\+)?)[^\w]*?(?:в месяц|месяц|месячно|год|месяц|mo|yr|\/мес)?/gi);
  return (hits&&hits.length)?hits.slice(0,6).join(' · ') + (m?` — из «${m.slice(0,120)}…`:'') : `— цены в источниках не названы (${m?m.slice(0,80)+'…':'нет'})`;
};
// альтернативы: из replicability (что можно воспроизвести/чем заменить) — поля конкурентов нет
const ALTS=s=>{const r=s.replicability||'';return r?`Прототип/замена по фактам ресёрча: ${r.slice(0,300)}…`:'—'};
// используемый API: ищем названия API-провайдеров в replicability
const USED_API=s=>{
  const r=(s.replicability||'')+' '+(s.summary||'');
  const m=r.match(/(?:OpenRouter|OpenAI|Anthropic|Claude|Google Gemini|Gemini|Replicate|Stable Diffusion|Twilio|Telnyx|Whisper|Stripe|Slack|Discord|Telegram(?: Bot)?|WhatsApp|HubSpot|Salesforce|Google Calendar|Microsoft Graph|TTS API|embeddings API)/gi);
  return (m&&m.length)?[...new Set(m)].slice(0,8).join(' · '):'— (API в тексте не названы)';
};
// MVP-сценарий: replicability = минимально воспроизводимый сценарий
const MVP_SCN=s=>{const r=s.replicability||'';return r?`${r.slice(0,320)}…`:'—'};
// стоимость выполнения: отдельного поля нет — честная пометка с зависимостью от объёма
const MVP_COST=s=>`— (отдельное поле не хранится; зависит от MVP: см. «Используемый API» и оцениваем по токенам сигнала)`;
// модель оплаты: извлекаем ключ монетизации (подписка/разовая/токены/freemium/реклама/B2B)
const PAY_MODEL=s=>{
  const m=(s.monetization||'').toLowerCase();
  const map=[['подписк','подписка/рекуррент'],['monthly/год','подписка'],['бесплатн','freemium/бесплатно'],['разов','разовая покупка'],['токен','виртуальные токены/кредиты'],['пожертв','пожертвования'],['реклам','реклама'],['комисс','комиссия'],['enterprise','B2B/enterprise'],['saas','SaaS'],['реклама','реклама'],['b2b','B2B']];
  const hit=map.find(([k])=>m.includes(k));
  return (s.monetization||'')?((hit?hit[1]:'не классифицировано')+' — '+s.monetization.slice(0,140)+'…'):'—';
};
// канал первых 100 посещений/20 контактов: отдельного поля нет — честная пометка
const CHANNEL_100=s=>{
  const u=s.origin_url||s.main_url||'';
  return `— (поле не хранится; домен ${u?u.replace(/^https?:\/\//,'').split('/')[0]:'—'}; канал-гипотезу ставить в «Решение оператора»)`;
};
// риски: отдельного поля нет — извлекаем маркеры риска из replicability/summary
const RISKS=s=>{
  const t=(s.summary||'')+' '+(s.replicability||'');
  const hits=t.match(/[^.!;]*(?:риск|сложно|не подтвержд|независим|юридическ|конфиденци|модерац|конкурент|зависимость от API|масштаб)[^.!;]*/gi);
  return (hits&&hits.length)?[...new Set(hits.map(h=>h.trim()))].slice(0,4).join(' · '):'— (риски в тексте не отмечены)';
};
async function tabService(id){
  const el=document.getElementById('app');
  el.innerHTML=`<div class="text-center py-5"><div class="spinner-border text-info"></div></div>`;
  const s=await api('service',{id});
  const u=svcUrl(s);
  const obs=s.observations||[];
  const chartId='chSvc';
  el.innerHTML=`
  <a href="#/" class="text-decoration-none"><i class="bi bi-arrow-left"></i> назад</a>
  <div class="card mt-2"><div class="card-body">
   <div class="d-flex align-items-center gap-3">
    <img src="${esc(s.favicon_url||fav(s))}" style="width:56px;height:56px;border-radius:12px" onerror="this.style.visibility='hidden'">
    <div><h2 class="mb-0">${esc(s.title)} ${s.is_new==1?'<span class="badge badge-new text-dark">NEW</span>':''}</h2>
     <div class="text-secondary small">App ID ${s.app_id} · обнаружен ${dt(s.first_seen_at)}</div></div>
    <div class="ms-auto text-end">${starsHtml(s.aistar, s.aistar_why, s.aistar_breakdown)}<div class="small text-secondary">AI-оценка идеи</div>${s.aistar_why?`<div class="small" style="max-width:260px">${esc(s.aistar_why)}</div>`:''}${s.aistar_breakdown?`<div class="small text-secondary" style="max-width:260px">${esc((()=>{try{const b=JSON.parse(s.aistar_breakdown);return 'идея '+b.idea+' · сборка '+b.build+' · спрос '+b.demand+' · деньги '+b.money+' · moat '+b.moat}catch(e){return ''}})())}</div>`:''}</div>
   </div>
   <div class="d-flex align-items-center gap-4 mt-3 p-2 rounded" style="background:#0f1c2e">
    <span><span class="small text-secondary d-block">Моя оценка</span>${opWidget(s.app_id, s.op_stars)}</span>
    <button class="btn btn-sm btn-outline-secondary ms-auto" onclick="hideSvc(${s.app_id}, ${s.hidden?0:1})"><i class="bi ${s.hidden?'bi-eye':'bi-eye-slash'}"></i> ${s.hidden?'Вернуть из скрытых':'Скрыть'}</button>
   </div>
   <p class="mt-3 mb-1">${esc(s.description||s.site_description||'Описание отсутствует.')}</p>
   <div class="d-flex gap-2 mt-2">
    ${u?`<a class="btn btn-sm btn-primary" href="${esc(u)}" target="_blank">Открыть сайт <i class="bi bi-box-arrow-up-right"></i></a>`:''}
    ${s.source_code_url?`<a class="btn btn-sm btn-outline-secondary" href="${esc(s.source_code_url)}" target="_blank">Исходники</a>`:''}
    <button class="btn btn-sm btn-outline-warning" onclick="doResearch(${s.app_id},this)"><i class="bi bi-search"></i> Исследовать (deepseek-flash)</button>
    <span id="resMsg" class="align-self-center small text-secondary"></span>
   </div>
  </div></div>
  ${s.research_status==='ok'?`
  <div class="card mt-3"><div class="card-body">
   <h5>Карточка <span class="text-secondary small">· факт-дата ${dt(s.researched_at)}</span></h5>
   <div class="table-responsive"><table class="table table-sm align-middle mb-1 small">
    <tbody>
     ${[['Кто платит', (s.monetization||'—')],
             ['Задача (job-to-be-done)', s.core_idea||'—'],
             ['Частота боли', PAIN_FREQ(s)],
             ['Фишка (главная фича)', s.main_feature||'—'],
             ['Проверенные цены', PRICED(s)],
             ['Модель оплаты', PAY_MODEL(s)],
             ['Канал первых 100 посещ. / 20 конт.', CHANNEL_100(s)],
             ['Рубрика 0–100 (монетизация)', s.monetization_score!=null?`${s.monetization_score} / 100`:'— (не оценена)'],
             ['Риски', RISKS(s)],
             ['Решение оператора', s.user_tag?esc(s.user_tag):'—'],
             ['Альтернативы', ALTS(s)],
             ['Используемый API', USED_API(s)],
             ['MVP-сценарий', MVP_SCN(s)],
             ['Стоимость выполнения', MVP_COST(s)]]
           .map(f=>`<tr><td class="text-info" style="width:170px;white-space:nowrap">${f[0]}</td>
             <td>${esc(f[1]||'—')}
               <div class="text-secondary" style="font-size:.85em;margin-top:2px">↳ источник: ${factSrc(s)} · дата факта: ${dt(s.researched_at)}</div>
             </td></tr>`).join('')}
    </tbody>
   </table></div>
  </div></div>
  <div class="card mt-3 border-info"><div class="card-body">
   <h5>План теста <span class="text-secondary small fw-normal">· pre-registration до запуска трафика (Э3.2)</span>
     <span class="badge ${tpComplete(s)?'text-bg-success':'text-bg-warning text-dark'} ${tpComplete(s)?'':'ms-1'}" id="tpBadge" style="${tpComplete(s)?'':'font-weight:700'}">${tpComplete(s)?'✓ план заполнен':'⚠ заполни до трафика'}</span></h5>
   <div class="row g-2 mt-1">
    ${['baseline','audience','sample_size','price','success_threshold','decision_date'].map(k=>`
      <div class="col-md-4"><label class="form-label small text-secondary mb-0">${tpLabel[k]||k}</label>
        <input type="text" class="form-control form-control-sm tp-in" data-k="${k}" data-id="${s.app_id}"
          value="${esc((s.test_plan&&s.test_plan[k])||'')}" placeholder="${tpPh[k]||''}" onchange="tpSave(${s.app_id})"></div>`).join('')}
   </div>
   <div class="d-flex align-items-center gap-2 mt-2">
     <button class="btn btn-sm btn-outline-info me-auto" onclick="tpSave(${s.app_id})">Сохранить план</button>
     <a class="btn btn-sm btn-outline-primary" target="_blank" href="landing.php?id=${s.app_id}"><i class="bi bi-rocket-takeoff"></i> Микро-лендинг</a>
     <span class="small text-secondary" id="tpMsg${s.app_id}"></span>
   </div>
  </div></div>
  <div class="card mt-3 border-warning"><div class="card-body">
   <h5>Пороги теста <span class="text-secondary small fw-normal">· считаются по событиям аналитики (Э3.3)</span></h5>
   <div id="testThresh${s.app_id}"><span class="text-secondary small">загрузка…</span></div>
   <div class="d-flex align-items-center gap-2 mt-2 flex-wrap">
     <button class="btn btn-sm btn-outline-warning" onclick="threshLoad(${s.app_id})"><i class="bi bi-arrow-clockwise"></i> Обновить пороги</button>
     <span class="small text-secondary me-2">журналировать:</span>
     <button class="btn btn-sm btn-outline-secondary" onclick="logEv(${s.app_id},'contact')">✉ контакт</button>
     <button class="btn btn-sm btn-outline-success" onclick="logEv(${s.app_id},'payment')">💳 оплата</button>
     <button class="btn btn-sm btn-outline-success" onclick="logEv(${s.app_id},'deposit')">🏦 депозит</button>
     <button class="btn btn-sm btn-outline-primary" onclick="logPilot(${s.app_id})">🚀 пилот (с бюджетом)</button>
     <span class="small text-secondary" id="evMsg${s.app_id}"></span>
   </div>
  </div></div>
  <div class="card mt-3"><div class="card-body">
   <h5>AI-ресёрч <span class="text-secondary small">· ${esc(s.model)} · ${dt(s.researched_at)} · уверенность ${s.confidence??'—'}/100</span></h5>
   <div class="row g-2 mt-1">
    ${[['Главная фишка',s.main_feature],['Идея',s.core_idea],['Аудитория',s.target_audience],
       ['Монетизация',s.monetization],['Вывод',s.summary]]
     .map(f=>`<div class="col-md-6"><div class="p-3 rounded" style="background:#0d131d"><b class="text-info d-block mb-1">${f[0]}</b>${esc(f[1]||'—')}</div></div>`).join('')}
   </div>
   ${s.sources.length?`<details class="mt-3"><summary class="text-secondary">Источники (${s.sources.length})</summary>
     <ul class="small mt-2">${s.sources.map(x=>`<li><a href="${esc(x)}" target="_blank">${esc(x)}</a></li>`).join('')}</ul></details>`:''}
  </div></div>`:s.research_status==='error'
   ?`<div class="alert alert-danger mt-3">Ошибка ресёрча: ${esc(s.error||'')}</div>`
   :`<div class="alert alert-secondary mt-3">Ещё не исследован — нажми «Исследовать».</div>`}
  <div class="card mt-3"><div class="card-body">
   <h5>Используемые модели</h5>
   ${s.models.length?`<table class="table table-sm table-sticky"><thead><tr><th>Модель</th><th>Место</th><th>Запросы</th><th>Токены</th><th>Сигнал</th></tr></thead>
    <tbody>${s.models.map(m=>`<tr><td>${esc(m.model_slug||m.model_permaslug)}</td><td>#${m.rank??'—'}</td><td>${fmtN(m.total_requests)}</td><td>${fmtN(m.total_tokens)}</td><td class="small text-secondary">${dt(m.last_seen_at)}</td></tr>`).join('')}</tbody></table>`
    :'<div class="text-secondary">Нет модельных сигналов.</div>'}
  </div></div>
  ${obs.length?`<div class="card mt-3"><div class="card-body"><h5>Динамика токенов</h5><canvas id="${chartId}" height="80"></canvas></div></div>`:''}`;
  if(obs.length){
    const pts=obs.filter(o=>+o.total_tokens>0);
    new Chart(document.getElementById(chartId),{type:'line',data:{labels:pts.map(o=>dt(o.observed_at)),
      datasets:[{label:'токены',data:pts.map(o=>+o.total_tokens),borderColor:'#4d7cff',tension:.3,pointRadius:2},
                {label:'запросы',data:pts.map(o=>+o.total_requests),borderColor:'#2ecc71',tension:.3,pointRadius:2,yAxisID:'y1'}]},
      options:{scales:{y:{ticks:{callback:v=>fmtN(v)}},y1:{position:'right',grid:{display:false}}}}});
  }
  threshLoad(s.app_id);  // Э3.3: пороги по событиям при открытии карточки
}

function feedResearchHtml(research){
  if(!research||research.status!=='ok')return '<section class="surface p-3 p-lg-4 mt-3"><div class="section-title">Research</div><div class="section-note mt-2">Исследование ещё не запускалось. Нажмите «Исследовать» в ленте.</div></section>';
  const d=research.details||{},site=d.site||{},materials=d.materials||[],models=d.models||[],repo=d.repo||{};
  const rows=models.map(m=>`<tr><td>${esc(m.model||'—')}</td><td>${fmtN(m.requests)}</td><td>${fmtN(m.tokens)}</td><td>${m.rank==null?'—':'#'+m.rank}</td></tr>`).join('');
  return `<section class="surface p-3 p-lg-4 mt-3"><div class="d-flex justify-content-between align-items-start"><div><div class="section-title">Research detail</div><div class="section-note mt-1">${esc(research.engine||'')} · ${esc(dt(research.researched_at||''))} · уточнения только вручную</div></div></div>
   <p class="hero-copy mt-3 mb-2">${esc(research.short_description||'')}</p>
   <div class="row g-2 mt-2"><div class="col-md-6"><div class="p-2 rounded" style="background:#0d131d"><b class="text-info d-block mb-1">Концепция</b>${esc(d.concept||'')}</div></div><div class="col-md-6"><div class="p-2 rounded" style="background:#0d131d"><b class="text-info d-block mb-1">Бизнес-идея</b>${esc(d.business_idea||'')}</div></div></div>
   <div class="row g-3 mt-2"><div class="col-lg-4"><div class="section-title" style="font-size:13px">Сайт</div>${site.url?`<a class="small" href="${esc(site.url)}" target="_blank" rel="noopener">${esc(site.url)}</a>`:'<div class="section-note">URL не найден</div>'}<div class="small mt-2">${esc(site.title||'')}</div><div class="section-note mt-1">${esc(site.description||site.error||'—')}</div>${site.text?`<div class="section-note mt-2" style="max-height:110px;overflow:auto">${esc(site.text.slice(0,600))}</div>`:''}</div>
   <div class="col-lg-4"><div class="section-title" style="font-size:13px">Материалы</div>${materials.length?`<ul class="small mt-2">${materials.map(m=>`<li><a href="${esc(m.url)}" target="_blank" rel="noopener">${esc(m.title||m.host||'источник')}</a>${m.snippet?`<div class="section-note">${esc(m.snippet.slice(0,140))}</div>`:''}</li>`).join('')}</ul>`:'<div class="section-note mt-2">Не найдены</div>'}</div>
   <div class="col-lg-4"><div class="section-title" style="font-size:13px">Репозиторий</div>${repo.full_name?`<div class="small mt-2">${esc(repo.full_name)} · ${fmtN(repo.stars)} ★ · ${esc(repo.language||'—')}</div>${repo.repo_description?`<div class="section-note mt-2">${esc(repo.repo_description)}</div>`:''}`:'<div class="section-note mt-2">Не найден</div>'}</div></div>
   <div class="col-12"><div class="section-title" style="font-size:13px">GitHub: ${esc(d.github?.url||repo.full_name||'')}</div><div class="section-note mt-1">${esc(d.github?.description||'—')} · ${fmtN(d.github?.stars||repo.stars||0)} ★ · ${esc(d.github?.language||repo.language||'—')}</div>${(d.github?.signals||[]).length?`<div class="small mt-2">${d.github.signals.map(x=>esc(x)).join(' · ')}</div>`:''}${(d.github?.files||[]).length?`<div class="section-note mt-1" style="max-height:110px;overflow:auto">${d.github.files.slice(0,30).map(x=>esc(x)).join(' · ')}</div>`:''}</div>
   <div class="col-12"><div class="section-title" style="font-size:13px">README</div><div class="section-note mt-1" style="max-height:150px;overflow:auto">${esc((d.readme||'').slice(0,1200)||'Не найден')}</div></div>
   <div class="mt-3"><div class="section-title" style="font-size:13px">Модели</div>${rows?`<div class="table-responsive"><table class="table table-sm mt-2"><thead><tr><th>Модель</th><th>Запросы</th><th>Токены</th><th>Ранг</th></tr></thead><tbody>${rows}</tbody></table></div>`:'<div class="section-note">Нет сигналов</div>'}</div></section>`;
}
async function tabPublicService(id){
 const el=document.getElementById('app');el.innerHTML='<div class="text-center py-5"><div class="spinner-border"></div></div>';
 const s=await api('public_service',{id}),c=categoryOf(s),u=svcUrl(s),obs=s.observations||[],repo=s.repo,chartId='publicServiceTrend';
 const research=await api('feed_research_view',{id});
 const last=obs.at(-1)||{},models=s.models||[];
 let topics=[];try{topics=JSON.parse(repo?.topics_json||'[]')}catch(e){}
 el.innerHTML=`<a href="${esc(window.serviceBack||'#/base')}" class="section-note text-decoration-none" onclick="window.serviceBack='#/base'"><i class="bi bi-arrow-left"></i> ${window.serviceBack?'Back to feed':'Back to project universe'}</a>
 <section class="hero-panel mt-3 mb-3"><div class="d-flex align-items-center gap-3"><img src="${esc(s.favicon_url||fav(s))}" style="width:54px;height:54px;border-radius:14px" onerror="this.style.visibility='hidden'"><div><span class="tag"><i class="bi ${c.icon} me-1"></i>${esc(c.name)}</span><h1 class="h2 mt-2 mb-1">${esc(s.title||'AI project')}</h1><div class="section-note">OpenRouter app ${s.app_id} · first observed ${esc(dt(s.first_seen_at))}</div></div></div><p class="hero-copy mt-3 mb-0">${esc(research.short_description||s.description||repo?.repo_description||'No public description is available yet.')}</p><div class="hero-actions">${u?`<a class="btn btn-glow px-3" href="${esc(u)}" target="_blank" rel="noopener">Visit product <i class="bi bi-box-arrow-up-right ms-1"></i></a>`:''}${repo?.full_name?`<a class="btn btn-quiet px-3" href="https://github.com/${encodeURIComponent(repo.owner)}/${encodeURIComponent(repo.repo)}" target="_blank" rel="noopener"><i class="bi bi-github me-1"></i>${esc(repo.full_name)}</a>`:s.source_code_url?`<a class="btn btn-quiet px-3" href="${esc(s.source_code_url)}" target="_blank" rel="noopener"><i class="bi bi-github me-1"></i>Source code</a>`:''}${favButton(s)}</div><div class="section-note mt-3">OpenRouter usage is a platform activity signal, not a measure of revenue or total users.</div></section>
 <div class="row g-3 mb-3"><div class="col-6 col-xl-3"><div class="surface metric"><div class="metric-label">Latest observed tokens</div><div class="metric-value">${fmtN(last.total_tokens||0)}</div></div></div><div class="col-6 col-xl-3"><div class="surface metric"><div class="metric-label">Latest observed requests</div><div class="metric-value">${fmtN(last.total_requests||0)}</div></div></div><div class="col-6 col-xl-3"><div class="surface metric"><div class="metric-label">Models detected</div><div class="metric-value">${fmtN(models.length)}</div></div></div><div class="col-6 col-xl-3"><div class="surface metric"><div class="metric-label">Repository</div><div class="metric-value">${repo?.stars!==null&&repo?.stars!==undefined?fmtN(repo.stars)+' ★':'—'}</div></div></div></div>
 <div class="row g-3"><div class="col-xl-8"><section class="surface p-3 p-lg-4"><div class="section-title">Usage history</div><div class="section-note">Observed OpenRouter requests and tokens</div>${obs.length?`<div class="chart-wrap mt-3"><canvas id="${chartId}"></canvas></div>`:'<div class="section-note mt-3">No historical observations for this project yet.</div>'}</section></div><div class="col-xl-4"><section class="surface p-3 p-lg-4 h-100"><div class="section-title">Project details</div><div class="list-row"><span class="rank-sub">Category</span><span class="ms-auto rank-title">${esc(c.name)}</span></div><div class="list-row"><span class="rank-sub">Launch date in radar</span><span class="ms-auto rank-title">${esc(dt(s.openrouter_created_at)||'—')}</span></div>${repo?`<div class="list-row"><span class="rank-sub">Language</span><span class="ms-auto rank-title">${esc(repo.language||'—')}</span></div><div class="list-row"><span class="rank-sub">License</span><span class="ms-auto rank-title">${esc(repo.license||'—')}</span></div><div class="list-row"><span class="rank-sub">Forks</span><span class="ms-auto rank-title">${fmtN(repo.forks||0)}</span></div>${repo.homepage?`<div class="list-row"><a class="rank-title" href="${esc(repo.homepage)}" target="_blank" rel="noopener">Repository homepage ↗</a></div>`:''}${topics.length?`<div class="d-flex gap-2 flex-wrap mt-3">${topics.slice(0,8).map(t=>`<span class="tag">${esc(t)}</span>`).join('')}</div>`:''}`:'<div class="section-note mt-3">No verified public repository metadata is available yet.</div>'}</section></div></div>
 <section class="surface p-3 p-lg-4 mt-3"><div class="section-title">Models used</div><div class="section-note mb-2">Model-level OpenRouter activity signals</div>${models.length?`<div class="table-responsive"><table class="table table-sm align-middle mb-0"><thead><tr><th>Model</th><th>Rank</th><th>Requests</th><th>Tokens</th><th>Last observed</th></tr></thead><tbody>${models.map(m=>`<tr><td>${esc(m.model_slug||m.model_permaslug||'—')}</td><td>${m.rank==null?'—':'#'+m.rank}</td><td>${fmtN(m.total_requests)}</td><td>${fmtN(m.total_tokens)}</td><td class="small text-secondary">${esc(dt(m.last_seen_at))}</td></tr>`).join('')}</tbody></table></div>`:'<div class="section-note">No model-level signals yet.</div>'}</section>${feedResearchHtml(research)}`;
 if(obs.length){const pts=obs.filter(o=>+o.total_tokens>0);new Chart(document.getElementById(chartId),{type:'line',data:{labels:pts.map(o=>dt(o.observed_at)),datasets:[{label:'Tokens',data:pts.map(o=>+o.total_tokens),borderColor:'#67dfbe',tension:.3,pointRadius:2,yAxisID:'y'},{label:'Requests',data:pts.map(o=>+o.total_requests),borderColor:'#819cff',tension:.3,pointRadius:2,yAxisID:'y1'}]},options:{maintainAspectRatio:false,plugins:{tooltip:{callbacks:{label:x=>fmtN(x.raw)}}},scales:{y:{ticks:{callback:v=>fmtN(v)}},y1:{position:'right',grid:{display:false},ticks:{callback:v=>fmtN(v)}}}}})}
}

window.doResearch=async(id,btn)=>{
  btn.disabled=true;const msg=document.getElementById('resMsg');msg.textContent='Скраплю сайт + deepseek-flash…';
  try{await runResearch(id);msg.textContent='Готово';tabService(id)}
  catch(e){msg.textContent='Сбой: '+esc(String(e).slice(0,80));btn.disabled=false}
};

/* ---------- роутинг ---------- */
async function route(){
  const h=location.hash||'#/';
  window.vibeTrack?.('spa_route',{route:h});
  const rawTab=h.startsWith('#/service/')?'':h.startsWith('#/category/')?'categories':h.slice(2).split(/[/?]/)[0]||'home';
  const mainTab=rawTab==='model'?'models':rawTab;
  document.querySelectorAll('.side-link[data-tab]').forEach(a=>a.classList.toggle('active',a.dataset.tab===mainTab||(a.dataset.tab==='home'&&mainTab==='')));
  document.getElementById('sidebar')?.classList.remove('open');
  try{
    if(h.startsWith('#/service/'))return await tabPublicService(+h.split('/')[2]);
    if(h.startsWith('#/category/'))return await tabCategory(h.split('/')[2]);
    if(h.startsWith('#/categories'))return await tabCategories();
    if(h.startsWith('#/base'))return await tabBase();
    if(h.startsWith('#/researched')||h.startsWith('#/catalog')){document.getElementById('app').innerHTML='<div class="surface p-4"><h2 class="h4">Operator workspace</h2><p class="section-note">Private research and write actions are not part of this public portal.</p><a class="btn btn-glow" href="#/">Back to public overview</a></div>';return}
    if(h==='#/saved')return await tabSaved();
    if(h.startsWith('#/feed'))return await tabFeed();
    if(h==='#/models')return await tabModels();
    if(h.startsWith('#/model/'))return await tabModel(decodeURIComponent(h.slice(8)));
    if(h.startsWith('#/discover'))return await tabDiscover();
    if(h==='#/spikes')return await tabSpikes();
    if(h.startsWith('#/charts'))return await tabCharts();
    return await tabHome();
  }catch(e){document.getElementById('app').innerHTML=`<div class="alert alert-danger">Ошибка: ${esc(e.message||e)}</div>`}
}
saveFavIds();
window.addEventListener('hashchange',route);
route();
</script>
<script defer src="/vibemetrics-consent.js"></script>
</body>
</html>
