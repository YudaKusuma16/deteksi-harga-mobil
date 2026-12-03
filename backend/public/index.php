<?php

header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization, X-Requested-With');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(204);
    exit;
}

require_once dirname(__DIR__) . '/app/Http/Controllers/DetectionController.php';

use App\Http\Controllers\DetectionController;

$envPath = dirname(__DIR__) . '/.env';
$env = [
    'DB_HOST' => '127.0.0.1',
    'DB_PORT' => '3306',
    'DB_DATABASE' => 'db_deteksi_harga_mobil',
    'DB_USERNAME' => 'root',
    'DB_PASSWORD' => '',
    'GEMINI_API_KEY' => getenv('GEMINI_API_KEY') ?: '',
];
if (file_exists($envPath)) {
    $lines = file($envPath, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES);
    foreach ($lines as $line) {
        $line = trim($line);
        if ($line === '' || str_starts_with($line, '#')) continue;
        if (str_contains($line, '=')) {
            [$k, $v] = explode('=', $line, 2);
            $env[trim($k)] = trim($v, " \t\n\r\0\x0B\"'");
        }
    }
}

$controller = new DetectionController($env);

$uri = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
$method = $_SERVER['REQUEST_METHOD'];

header('Content-Type: application/json; charset=utf-8');

try {
    if ($uri === '/api/health' && $method === 'GET') {
        echo json_encode($controller->health());
        exit;
    }

    if ($uri === '/api/metadata' && $method === 'GET') {
        echo json_encode($controller->metadata());
        exit;
    }

    if ($uri === '/api/catalog' && $method === 'GET') {
        echo json_encode($controller->catalog());
        exit;
    }

    if ($uri === '/api/analytics' && $method === 'GET') {
        echo json_encode($controller->analytics());
        exit;
    }

    if ($uri === '/api/detect-and-recommend' && $method === 'POST') {
        $rawBody = file_get_contents('php://input');
        $payload = json_decode($rawBody, true) ?? [];
        echo json_encode($controller->detectAndRecommend($payload));
        exit;
    }

    if ($uri === '/api/chat' && $method === 'POST') {
        $rawBody = file_get_contents('php://input');
        $payload = json_decode($rawBody, true) ?? [];
        echo json_encode($controller->chatWithAi($payload));
        exit;
    }

    if (preg_match('#^/api/logs/(\d+)$#', $uri, $matches) && $method === 'DELETE') {
        echo json_encode($controller->deleteLog((int)$matches[1]));
        exit;
    }

    if ($uri === '/' || $uri === '') {
        echo json_encode([
            'app' => 'OtoNusantara — Sistem Deteksi Harga & Rekomendasi Mobil Indonesia',
            'status' => 'running',
            'endpoints' => ['/api/health', '/api/metadata', '/api/catalog', '/api/analytics', '/api/detect-and-recommend', '/api/chat']
        ]);
        exit;
    }

    http_response_code(404);
    echo json_encode(['error' => 'Endpoint not found', 'uri' => $uri]);
} catch (\Throwable $e) {
    http_response_code(500);
    echo json_encode([
        'error' => $e->getMessage(),
    ]);
}
