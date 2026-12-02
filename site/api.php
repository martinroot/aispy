<?php
declare(strict_types=1);
/* AI Spy API — тонкий прокси к python-хелперу (в PHP нет pdo_sqlite). */
error_reporting(0);
require __DIR__ . '/auth.php';

$action = preg_replace('/[^a-z0-9_]/', '', $_GET['action'] ?? '');
$publicActions = ['base', 'stats', 'fresh', 'oss', 'public_service', 'metrics', 'model_index', 'i18n', 'feed_research_view', 'feed_research'];
$publicPost = ['feed_research'];
if (!in_array($action, $publicActions, true)) {
    aispy_auth_guard_json();
} elseif (($_SERVER['REQUEST_METHOD'] ?? 'GET') !== 'GET' && !in_array($action, $publicPost, true)) {
    header('Allow: GET');
    http_response_code(405);
    exit;
}
// Admin mutations and paid OpenRouter actions must be same-origin POSTs and authenticated.
$mutating = ['rank', 'oprate', 'hide', 'doresearch', 'evals', 'pipe', 'testplan', 'track', 'translate_feed', 'save_i18n', 'feed_research'];
if (in_array($action, $mutating, true)) {
    if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
        header('Allow: POST');
        http_response_code(405);
        exit;
    }
    $origin = (string)($_SERVER['HTTP_ORIGIN'] ?? '');
    $originHost = parse_url($origin, PHP_URL_HOST);
    $originScheme = parse_url($origin, PHP_URL_SCHEME);
    $host = parse_url('//'.(string)($_SERVER['HTTP_HOST'] ?? ''), PHP_URL_HOST);
    $scheme = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? 'https' : 'http';
    if (!$originHost || !$host || strtolower($originHost) !== strtolower($host) || strtolower((string)$originScheme) !== $scheme) {
        http_response_code(403);
        exit;
    }
    $contentType = strtolower((string)($_SERVER['CONTENT_TYPE'] ?? ''));
    if (strpos($contentType, 'application/json') !== 0) {
        http_response_code(415);
        exit;
    }
}
if (!$action) {
    http_response_code(400);
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode(['error' => 'no action']);
    exit;
}

$params = [
    'q'    => (string)($_GET['q'] ?? ''),
    'sort' => (string)($_GET['sort'] ?? ''),
    'dir'  => (string)($_GET['dir'] ?? ''),
    'id'     => (int)($_GET['id'] ?? 0),
    'limit'  => (int)($_GET['limit'] ?? 0),
    'offset' => (int)($_GET['offset'] ?? 0),
    'window' => (string)($_GET['window'] ?? ''),
    'lang'   => (string)($_GET['lang'] ?? ''),
];
if ($action === 'rank' || $action === 'oprate' || $action === 'hide' || $action === 'doresearch' || $action === 'evals' || $action === 'pipe' || $action === 'landing' || $action === 'track' || $action === 'testplan' || $action === 'teststatus' || $action === 'translate_feed' || $action === 'save_i18n' || $action === 'feed_research') {
    $in = json_decode(file_get_contents('php://input') ?: '[]', true) ?: [];
    if ($action === 'feed_research') {
        $params['id'] = (int)($in['id'] ?? ($_GET['id'] ?? 0));
        $params['force'] = !empty($in['force']) ? 1 : 0;
    } elseif ($action === 'translate_feed' || $action === 'save_i18n') {
        $params['lang'] = (string)($in['lang'] ?? 'ru');
        if ($action === 'translate_feed') {
            $params['limit'] = (int)($in['limit'] ?? 10);
            $params['offset'] = (int)($in['offset'] ?? 0);
        } else {
            $params['items'] = (array)($in['items'] ?? []);
        }
    } elseif ($action === 'rank') {
        $params['ids'] = array_map('intval', (array)($in['ids'] ?? []));
        if (isset($in['limit'])) $params['limit'] = (int)$in['limit'];
    } else {
        $params['id'] = (int)($in['id'] ?? ($_GET['id'] ?? 0));
        if ($action === 'oprate') $params['stars'] = (int)($in['stars'] ?? ($_GET['stars'] ?? 0));
        if ($action === 'hide')   $params['hidden'] = (int)($in['hidden'] ?? ($_GET['hidden'] ?? 1));
        if ($action === 'evals') {
            $params['selection']   = (string)($in['selection'] ?? ($_GET['selection'] ?? ''));
            $params['rating']      = (string)($in['rating'] ?? ($_GET['rating'] ?? ''));
            $params['monetization'] = (string)($in['monetization'] ?? ($_GET['monetization'] ?? ''));
        }
        if ($action === 'pipe') $params['status'] = (string)($in['status'] ?? ($_GET['status'] ?? ''));
        if ($action === 'track') {
            $params['event']    = (string)($in['event'] ?? ($_GET['event'] ?? ''));
            $params['referrer'] = (string)($in['referrer'] ?? ($_GET['referrer'] ?? ''));
            $params['ua']       = (string)($in['ua'] ?? ($_GET['ua'] ?? ''));
        }
        if ($action === 'testplan') {
            foreach (['baseline','audience','sample_size','price','success_threshold','decision_date'] as $k) {
                $params[$k] = (string)($in[$k] ?? ($_GET[$k] ?? ''));
            }
        }
    }
}
if ($action === 'researched' || $action === 'catalog' || $action === 'export') {
    $params['view'] = (string)($_GET['view'] ?? '');
}
if ($action === 'export') {
    $params['format'] = (string)($_GET['format'] ?? '');
}

$req = json_encode(['action' => $action, 'params' => $params], JSON_UNESCAPED_UNICODE);
$cmd = '/usr/bin/python3 /var/lib/aispy/openrouter-radar/tools/aispy_helper.py '
     . escapeshellarg($req) . ' 2>&1';
$raw = shell_exec($cmd);
if ($raw === null || trim($raw) === '') {
    http_response_code(502);
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode(['error' => 'helper failed']);
    exit;
}
// python печатает только JSON; если в выводе мусор — берём последнюю строку-объект
$lines = array_values(array_filter(array_map('trim', explode("\n", $raw))));
$json = end($lines);
$result = json_decode((string)$json, true);
if (!is_array($result)) {
    http_response_code(502);
    echo json_encode(['error' => 'invalid helper response']);
    exit;
}
// Public APIs expose only catalog/usage data, never operator research state.
if ($action === 'base' && isset($result['data']) && is_array($result['data'])) {
    foreach ($result['data'] as &$row) unset($row['researched']);
    unset($row);
}
if ($action === 'stats') {
    $count = (int)($result['totals']['services'] ?? 0);
    $result['totals'] = ['services' => $count];
}
header('Content-Type: application/json; charset=utf-8');
echo json_encode($result, JSON_UNESCAPED_UNICODE);
