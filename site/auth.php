<?php
declare(strict_types=1);
/* AI Spy — веб-авторизация: форма входа + серверная сессия.
   Заменяет браузерное окно nginx Basic Auth. Хаши паролей берём из того же
   файла, что использовался для Basic Auth (bcrypt), — секретов не дублируем.

   Подключение в защищаемых страницах:
       require __DIR__ . '/auth.php';
       aispy_auth_guard();        // HTML-страницы: показывает форму входа
       aispy_auth_guard_json();   // api.php: отдаёт 401 JSON без формы
*/

const AISPY_AUTH_FILE     = '/etc/nginx/aispy.htpasswd';
const AISPY_THROTTLE_DIR  = '/var/lib/aispy/auth';
const AISPY_MAX_FAILS     = 10;    // попыток на IP
const AISPY_FAIL_WINDOW   = 600;   // за 10 минут
const AISPY_SESSION_NAME  = 'aispy_sid';

function aispy_is_https(): bool
{
    if (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') {
        return true;
    }
    return ($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https';
}

function aispy_auth_boot(): void
{
    if (session_status() === PHP_SESSION_ACTIVE) {
        return;
    }
    session_set_cookie_params([
        'lifetime' => 0,
        'path'     => '/',
        'secure'   => aispy_is_https(),
        'httponly' => true,
        'samesite' => 'Lax',
    ]);
    session_name(AISPY_SESSION_NAME);
    session_start();

    // выход
    if (isset($_GET['logout'])) {
        $_SESSION = [];
        if (ini_get('session.use_cookies')) {
            $p = session_get_cookie_params();
            setcookie(AISPY_SESSION_NAME, '', time() - 42000, $p['path'], $p['domain'], (bool)$p['secure'], (bool)$p['httponly']);
        }
        session_destroy();
        header('Location: ' . aispy_base() . 'login.php?logged_out=1');
        exit;
    }
}

function aispy_base(): string
{
    // каталог приложения (/aispy), независимо от текущего скрипта
    $dir = rtrim(str_replace('\\', '/', dirname((string)($_SERVER['SCRIPT_NAME'] ?? '/aispy/index.php'))), '/');
    return ($dir === '' ? '' : $dir) . '/';
}

function aispy_safe_next(?string $next): ?string
{
    $next = (string)$next;
    if ($next === '' || $next[0] !== '/' || str_starts_with($next, '//')) {
        return null;
    }
    if (preg_match('#^/[A-Za-z0-9._~!$&\'()*+,;=:@%/-]*$#', $next) !== 1) {
        return null;
    }
    if (stripos($next, 'logout') !== false) {
        return null;
    }
    return $next;
}

function aispy_client_ip(): string
{
    return (string)($_SERVER['REMOTE_ADDR'] ?? '0.0.0.0');
}

function aispy_login_hash(string $user): ?string
{
    if (!is_readable(AISPY_AUTH_FILE)) {
        return null;
    }
    foreach (file(AISPY_AUTH_FILE, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) ?: [] as $line) {
        $parts = explode(':', trim($line), 2);
        if (count($parts) === 2 && hash_equals($parts[0], $user)) {
            return $parts[1];
        }
    }
    return null;
}

function aispy_throttle_state(): array
{
    $file = AISPY_THROTTLE_DIR . '/fails.json';
    $data = [];
    if (is_readable($file)) {
        $data = json_decode((string)file_get_contents($file), true) ?: [];
    }
    $now = time();
    $ip = aispy_client_ip();
    $hits = array_values(array_filter((array)($data[$ip] ?? []), static fn($t) => $now - (int)$t < AISPY_FAIL_WINDOW));
    $data[$ip] = $hits;
    return [$data, $hits, $file];
}

function aispy_throttled(): bool
{
    [, $hits] = aispy_throttle_state();
    return count($hits) >= AISPY_MAX_FAILS;
}

function aispy_note_failure(): void
{
    [$data, $hits, $file] = aispy_throttle_state();
    $hits[] = time();
    $data[aispy_client_ip()] = $hits;
    // держим файл небольшим: старые IP выкидываем
    $now = time();
    foreach ($data as $ip => $ts) {
        $data[$ip] = array_values(array_filter((array)$ts, static fn($t) => $now - (int)$t < AISPY_FAIL_WINDOW));
        if (!$data[$ip]) {
            unset($data[$ip]);
        }
    }
    if (!is_dir(AISPY_THROTTLE_DIR)) {
        @mkdir(AISPY_THROTTLE_DIR, 0770, true);
    }
    @file_put_contents($file, json_encode($data), LOCK_EX);
}

function aispy_clear_failures(): void
{
    [$data, , $file] = aispy_throttle_state();
    unset($data[aispy_client_ip()]);
    @file_put_contents($file, json_encode($data), LOCK_EX);
}

function aispy_is_logged_in(): bool
{
    return !empty($_SESSION['aispy_user']);
}

function aispy_login_page(?string $error, ?string $next, bool $loggedOut = false): void
{
    $base = aispy_base();
    $action = htmlspecialchars($base . 'login.php', ENT_QUOTES, 'UTF-8');
    $nextField = htmlspecialchars((string)$next, ENT_QUOTES, 'UTF-8');
    $err = $error !== null ? '<div class="err">' . htmlspecialchars($error, ENT_QUOTES, 'UTF-8') . '</div>' : '';
    $ok = $loggedOut ? '<div class="ok">Вы вышли из системы.</div>' : '';
    http_response_code(200);
    header('Content-Type: text/html; charset=utf-8');
    echo <<<HTML
<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Вход — AI Spy</title>
<style>
 body{margin:0;background:#0b0f17;color:#e2e8f0;font-family:system-ui,Segoe UI,Roboto,sans-serif;
      display:flex;min-height:100vh;align-items:center;justify-content:center}
 .card{width:340px;background:#0f1524;border:1px solid #1f2937;border-radius:14px;padding:26px}
 h1{font-size:18px;margin:0 0 4px}
 p.sub{color:#8b98ad;font-size:12px;margin:0 0 18px}
 label{display:block;font-size:12px;color:#9fb0c9;margin:12px 0 4px}
 input{width:100%;box-sizing:border-box;padding:10px;border-radius:9px;border:1px solid #2b3648;
       background:#0b0f17;color:#e2e8f0;font-size:14px}
 button{width:100%;margin-top:18px;padding:11px;border:0;border-radius:9px;background:#38bdf8;
        color:#082f49;font-weight:700;font-size:14px;cursor:pointer}
 .err{margin-top:14px;padding:9px 11px;border-radius:8px;background:#3b1418;color:#ffb4b4;font-size:12px}
 .ok{margin-top:14px;padding:9px 11px;border-radius:8px;background:#12301f;color:#9be6b4;font-size:12px}
</style>
</head>
<body>
<form class="card" method="post" action="$action">
 <h1>AI&nbsp;Spy</h1>
 <p class="sub">Радар OpenRouter-сервисов — вход оператора</p>
 <input type="hidden" name="next" value="$nextField">
 <label for="u">Логин</label>
 <input id="u" name="username" autocomplete="username" autocapitalize="none" required autofocus>
 <label for="p">Пароль</label>
 <input id="p" name="password" type="password" autocomplete="current-password" required>
 <button type="submit">Войти</button>
 $err$ok
</form>
<script defer src="/vibemetrics-consent.js"></script>
</body>
</html>
HTML;
    exit;
}

/* Пробуем принять POST-форму входа. Возвращает true, если пользователь вошёл. */
function aispy_handle_login(): bool
{
    if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST' || !isset($_POST['username'], $_POST['password'])) {
        return false;
    }
    $user = (string)$_POST['username'];
    $pass = (string)$_POST['password'];
    $next = aispy_safe_next($_POST['next'] ?? null);

    if (aispy_throttled()) {
        aispy_login_page('Слишком много попыток входа. Подождите 10 минут.', $next);
    }
    $hash = aispy_login_hash($user);
    if ($hash !== null && password_verify($pass, $hash)) {
        session_regenerate_id(true);
        $_SESSION['aispy_user'] = $user;
        $_SESSION['aispy_login_at'] = time();
        aispy_clear_failures();
        header('Location: ' . ($next ?: aispy_base()));
        exit;
    }
    aispy_note_failure();
    aispy_login_page('Неверный логин или пароль.', $next);
}

function aispy_auth_guard(bool $json = false): void
{
    aispy_auth_boot();
    if (aispy_is_logged_in()) {
        return;
    }
    if (aispy_handle_login()) {
        return;
    }
    $next = aispy_safe_next($_SERVER['REQUEST_URI'] ?? null);
    if ($json) {
        http_response_code(401);
        header('Content-Type: application/json; charset=utf-8');
        echo json_encode(['error' => 'Требуется вход', 'login_url' => aispy_base() . 'login.php']);
        exit;
    }
    header('Location: ' . aispy_base() . 'login.php' . ($next ? '?next=' . urlencode($next) : ''));
    exit;
}

function aispy_auth_guard_json(): void
{
    aispy_auth_guard(true);
}

function aispy_current_user(): string
{
    return (string)($_SESSION['aispy_user'] ?? '');
}
