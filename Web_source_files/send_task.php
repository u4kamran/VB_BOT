<?php

$action = $_POST['action'];
$start = $_POST['start'];
$end = $_POST['end'];

$url = "https://abc123.ngrok-free.app/create_task?action=$action&start=$start&end=$end";

$response = file_get_contents($url);

echo $response;

?>