<!doctype html>
<html lang="en" data-bs-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Privacy & analytics — AI Spy</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@6.0.0-alpha.1/dist/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-B/GM4XqrwHnWXNOWMbloTmrYXZg10cakYGmpfsR/bbzQ6JAJI4ihuyADKLnBgrCe" crossorigin="anonymous">
<link href="portal.css" rel="stylesheet">
<style>
.privacy-wrap{max-width:860px;margin:42px auto;padding:0 18px}.privacy-card{padding:clamp(22px,4vw,42px);border:1px solid rgba(180,198,235,.12);border-radius:20px;background:linear-gradient(145deg,#121b29,#101722)}
.privacy-card h1{font-size:clamp(28px,4vw,42px);letter-spacing:-.04em}.privacy-card h2{font-size:18px;margin-top:28px}.privacy-card p,.privacy-card li{color:#aebbd0;line-height:1.7}.privacy-card a{color:#78dfca}.eyebrow{font-size:10px;letter-spacing:.16em;color:#86dcca;text-transform:uppercase;font-weight:700}
</style>
</head>
<body>
<div class="privacy-wrap">
 <a href="index.php#/" class="text-decoration-none text-secondary">← AI Spy</a>
 <article class="privacy-card mt-3">
  <div class="eyebrow">Public portal · analytics disclosure</div>
  <h1 class="mt-2">Privacy & analytics</h1>
  <p>AI Spy uses VibeMetrics to measure aggregate visits across all public pages. The tracker loads automatically; there is no consent prompt. This is an analytics-only portal — no accounts, no personal profiles, no advertising cookies.</p>
  <h2>What the tracker collects</h2>
  <ul>
   <li>Page-view events with a random pseudonymous visitor/session identifier stored in the browser.</li>
   <li>Page path, referrer origin, and UTM campaign tags.</li>
   <li>Approximate active time, maximum scroll depth, and a country estimate.</li>
  </ul>
  <p>AI Spy does not send your name or email to VibeMetrics and does not call an identify function. The VibeMetrics documentation states its collector stores a country code rather than the raw IP or full User-Agent. Loading the tracker connects your browser to vibemetrics.click.</p>
  <h2>How to opt out</h2>
  <p>Browser Do Not Track is honored by the VibeMetrics script. You can also block vibemetrics.click with a standard content blocker or browser setting; the portal remains fully usable without analytics.</p>
  <h2>Provider</h2>
  <p>VibeMetrics — <a href="https://vibemetrics.click/">site</a>, <a href="https://vibemetrics.click/agent.md">technical documentation</a>.</p>
 </article>
</div>
<script defer src="/vibemetrics-consent.js"></script>
</body>
</html>
