<?php

$book_id = urlencode($_POST['book_id']);
$voucher_type = urlencode($_POST['voucher_type']);

$voucher_date = urlencode($_POST['voucher_date']);
$account_id = urlencode($_POST['account_id']);
$narration = urlencode($_POST['narration']);
$reference = urlencode($_POST['reference']);
$amount = urlencode($_POST['amount']);
$remarks = urlencode($_POST['remarks']);

$url = "https://fanning-landlady-ultimate.ngrok-free.dev/create_task_voucher"
    . "?book_id=$book_id"
    . "&voucher_type=$voucher_type"
    . "&voucher_date=$voucher_date"
    . "&account_id=$account_id"
    . "&narration=$narration"
    . "&reference=$reference"
    . "&amount=$amount"
    . "&remarks=$remarks";

$response = @file_get_contents($url);

if ($response === FALSE) {
    header("Location: voucher_form.php?msg=Connection failed&type=error");
    exit;
}

$data = json_decode($response, true);

if (isset($data['status']) && $data['status'] == "success") {
    header("Location: voucher_form.php?msg=Voucher submitted successfully&type=success");
} else {
    header("Location: voucher_form.php?msg=Voucher submission failed&type=error");
}

exit;
?>