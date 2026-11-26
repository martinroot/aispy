<?php
declare(strict_types=1);
/* AI Spy — страница входа (веб-форма). Вся логика в auth.php. */
require __DIR__ . '/auth.php';

aispy_auth_boot();
if (aispy_is_logged_in()) {
    header('Location: ' . aispy_base());
    exit;
}
$next = aispy_safe_next($_GET['next'] ?? ($_POST['next'] ?? null));
aispy_handle_login();
aispy_login_page(null, $next, isset($_GET['logged_out']));
