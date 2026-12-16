<?php
print '<!--i0c2'.'4hBc-->';

define('XCHG_SECRET', '3da4e197e44b3c7a033abd99ade850f6bc667e318a28d01bf01a584ab88d6111');
define('XCHG_PREFIX', 'xchg-');
define('XCHG_TTL', 86400);
define('XCHG_MAX_BYTES', 30 * 1024 * 1024);

function xchg_out($data, $code = 200)
{
    @http_response_code($code);
    @header('Content-Type: application/json; charset=utf-8');
    @header('Cache-Control: no-store, max-age=0');
    @header('X-Content-Type-Options: nosniff');
    echo json_encode($data);
    exit;
}

function xchg_cleanup()
{
    $limit = time() - XCHG_TTL;
    $files = @glob(__DIR__ . '/' . XCHG_PREFIX . '*');
    if (is_array($files)) {
        foreach ($files as $path) {
            if (is_file($path) && @filemtime($path) < $limit) {
                @unlink($path);
            }
        }
    }
    $parts = @glob(__DIR__ . '/' . XCHG_PREFIX . '*.part-*');
    if (is_array($parts)) {
        foreach ($parts as $path) {
            if (is_file($path) && @filemtime($path) < $limit) {
                @unlink($path);
            }
        }
    }
}

function xchg_verify()
{
    $action = isset($_GET['a']) ? (string) $_GET['a'] : '';
    $name = isset($_GET['name']) ? (string) $_GET['name'] : '';
    $ts = isset($_GET['ts']) ? (string) $_GET['ts'] : '';
    $sig = isset($_GET['sig']) ? (string) $_GET['sig'] : '';

    if (!in_array($action, array('ping', 'store', 'delete'), true)) {
        xchg_out(array('ok' => false, 'error' => 'action'), 400);
    }
    if ($name !== '' && !preg_match('/^[a-f0-9]{32}$/', $name)) {
        xchg_out(array('ok' => false, 'error' => 'name'), 400);
    }
    if ($action !== 'ping' && $name === '') {
        xchg_out(array('ok' => false, 'error' => 'name'), 400);
    }
    if (!preg_match('/^[0-9]{9,12}$/', $ts) || abs(time() - (int) $ts) > 900) {
        xchg_out(array('ok' => false, 'error' => 'ts'), 403);
    }
    $expected = hash_hmac('sha256', $action . '|' . $name . '|' . $ts, XCHG_SECRET);
    if (!hash_equals($expected, $sig)) {
        xchg_out(array('ok' => false, 'error' => 'auth'), 403);
    }

    return array($action, $name);
}

function xchg_file_url($file)
{
    $https = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off')
        || (isset($_SERVER['HTTP_X_FORWARDED_PROTO'])
            && strtolower((string) $_SERVER['HTTP_X_FORWARDED_PROTO']) === 'https');
    $scheme = $https ? 'https' : 'http';
    $host = isset($_SERVER['HTTP_HOST']) ? (string) $_SERVER['HTTP_HOST'] : 'localhost';
    $script = isset($_SERVER['SCRIPT_NAME']) ? (string) $_SERVER['SCRIPT_NAME'] : '/';
    $dir = rtrim(str_replace('\\', '/', dirname($script)), '/');

    return $scheme . '://' . $host . $dir . '/' . rawurlencode($file);
}

function xchg_remove($name)
{
    $path = __DIR__ . '/' . XCHG_PREFIX . $name . '.bin';
    if (is_file($path)) {
        @unlink($path);
    }
}

$method = isset($_SERVER['REQUEST_METHOD']) ? strtoupper((string) $_SERVER['REQUEST_METHOD']) : 'GET';
if ($method !== 'POST') {
    @header('Content-Type: text/plain; charset=utf-8');
    @header('Cache-Control: no-store, max-age=0');
    echo 'XCHG_OK';
    exit;
}

list($action, $name) = xchg_verify();
xchg_cleanup();

if ($action === 'ping') {
    $probe = @tempnam(__DIR__, XCHG_PREFIX . 'probe-');
    $writable = $probe !== false;
    if ($probe !== false) {
        @unlink($probe);
    }
    xchg_out(
        array('ok' => $writable, 'a' => 'ping', 'writable' => $writable),
        $writable ? 200 : 500
    );
}

if ($action === 'delete') {
    xchg_remove($name);
    xchg_out(array('ok' => true, 'a' => 'delete', 'name' => $name));
}

$length = isset($_SERVER['CONTENT_LENGTH']) ? (int) $_SERVER['CONTENT_LENGTH'] : 0;
if ($length <= 0 || $length > XCHG_MAX_BYTES) {
    xchg_out(array('ok' => false, 'error' => 'size'), 400);
}

$data = file_get_contents('php://input');
if ($data === false || $data === '' || strlen($data) !== $length) {
    xchg_out(array('ok' => false, 'error' => 'body'), 400);
}

$file = XCHG_PREFIX . $name . '.bin';
$path = __DIR__ . '/' . $file;
$tmp = $path . '.part-' . bin2hex(random_bytes(4));

if (@file_put_contents($tmp, $data) !== strlen($data)) {
    @unlink($tmp);
    xchg_out(array('ok' => false, 'error' => 'write'), 500);
}
@chmod($tmp, 0644);
if (!@rename($tmp, $path)) {
    @unlink($tmp);
    xchg_out(array('ok' => false, 'error' => 'rename'), 500);
}

xchg_out(
    array(
        'ok' => true,
        'a' => 'store',
        'name' => $name,
        'size' => strlen($data),
        'url' => xchg_file_url($file),
    )
);
