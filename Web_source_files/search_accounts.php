<?php

$q = isset($_GET['q']) ? trim($_GET['q']) : '';

if ($q === '') {
    header('Content-Type: application/json');
    echo '[]';
    exit;
}

$url = "https://fanning-landlady-ultimate.ngrok-free.dev/search_accounts?q=" . urlencode($q);

$response = @file_get_contents($url);

header('Content-Type: application/json');

if ($response === false) {
    echo '[]';
    exit;
}

echo $response;