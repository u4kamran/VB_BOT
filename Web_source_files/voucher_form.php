<?php
$msg = "";
$type = "";

if (isset($_GET['msg'])) {
    $msg = $_GET['msg'];
    $type = $_GET['type'];
}
?>

<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ERP Voucher Entry Portal</title>

<style>
*{
    margin:0;
    padding:0;
    box-sizing:border-box;
    font-family:Arial,sans-serif;
}

body{
    min-height:100vh;
    background:linear-gradient(135deg,#0f172a,#1e40af);
    display:flex;
    justify-content:center;
    align-items:center;
    padding:20px;
}

.container{
    width:100%;
    max-width:800px;
    background:white;
    border-radius:20px;
    overflow:hidden;
    box-shadow:0 20px 50px rgba(0,0,0,0.25);
}

.header{
    background:linear-gradient(135deg,#2563eb,#1d4ed8);
    color:white;
    padding:30px;
    text-align:center;
}

.header h1{
    font-size:30px;
}

.form-section{
    padding:35px;
}

.menu-buttons{
    display:flex;
    gap:10px;
    margin-bottom:25px;
    flex-wrap:wrap;
}

.menu-buttons button{
    flex:1;
    min-width:180px;
}

.form-group{
    margin-bottom:20px;
}

label{
    display:block;
    margin-bottom:8px;
    font-weight:bold;
    color:#1e293b;
}

input, select, textarea{
    width:100%;
    padding:14px;
    border:1px solid #cbd5e1;
    border-radius:10px;
    font-size:15px;
}

textarea{
    resize:vertical;
    min-height:100px;
}

button{
    width:100%;
    padding:16px;
    border:none;
    border-radius:12px;
    color:white;
    font-size:16px;
    font-weight:bold;
    cursor:pointer;
}

.submit-btn{
    background:linear-gradient(135deg,#16a34a,#15803d);
}

.cash-receipt{
    background:linear-gradient(135deg,#2563eb,#1d4ed8);
}

.cash-payment{
    background:linear-gradient(135deg,#dc2626,#b91c1c);
}

.jv-btn{
    background:linear-gradient(135deg,#7c3aed,#6d28d9);
}

button:hover{
    opacity:0.95;
}

.message{
    margin-bottom:20px;
    padding:15px;
    border-radius:10px;
    text-align:center;
    font-weight:bold;
}

.success{
    background:#dcfce7;
    color:#166534;
}

.error{
    background:#fee2e2;
    color:#991b1b;
}

.search-results{
    border:1px solid #cbd5e1;
    border-radius:10px;
    max-height:250px;
    overflow-y:auto;
    background:white;
    margin-top:5px;
    display:none;
}

.search-item{
    padding:12px;
    cursor:pointer;
    border-bottom:1px solid #e2e8f0;
}

.search-item:hover{
    background:#eff6ff;
}
</style>

<script>
function getCurrentDate() {
    const today = new Date();
    let day = String(today.getDate()).padStart(2, '0');
    let month = String(today.getMonth() + 1).padStart(2, '0');
    let year = today.getFullYear();
    return day + '-' + month + '-' + year;
}

function setCashReceipt() {
    document.getElementsByName('book_id')[0].value = '1';
    document.getElementsByName('voucher_type')[0].value = 'receipt';
    document.getElementsByName('narration')[0].value = 'CASH REC FROM ';
    document.getElementsByName('voucher_date')[0].value = getCurrentDate();
    document.getElementsByName('voucher_date')[0].focus();
}

function setCashPayment() {
    document.getElementsByName('book_id')[0].value = '1';
    document.getElementsByName('voucher_type')[0].value = 'payment';
    document.getElementsByName('narration')[0].value = 'CASH PAID TO ';
    document.getElementsByName('voucher_date')[0].value = getCurrentDate();
    document.getElementsByName('voucher_date')[0].focus();
}

function setJV() {
    document.getElementsByName('book_id')[0].value = '1';
    document.getElementsByName('voucher_type')[0].value = 'jv';
    document.getElementsByName('narration')[0].value = '';
    document.getElementsByName('voucher_date')[0].value = getCurrentDate();
    document.getElementsByName('voucher_date')[0].focus();
}

function searchAccount() {

    var q = document.getElementsByName('account_search')[0].value;
    var box = document.getElementById('searchResults');

    if (q.length < 2) {
        box.innerHTML = '';
        box.style.display = 'none';
        return;
    }

    var xhr = new XMLHttpRequest();

    xhr.onreadystatechange = function() {

        if (xhr.readyState == 4 && xhr.status == 200) {

            var data = JSON.parse(xhr.responseText);

            box.innerHTML = '';

            if (data.length == 0) {
                box.style.display = 'none';
                return;
            }

            for (var i = 0; i < data.length; i++) {

                var row = document.createElement('div');
                row.className = 'search-item';
                row.innerHTML = data[i].ac_id + ' - ' + data[i].ac_title;

                row.setAttribute('data-id', data[i].ac_id);
                row.setAttribute('data-title', data[i].ac_title);

                row.onclick = function() {
                    document.getElementsByName('account_id')[0].value = this.getAttribute('data-id');
                    document.getElementsByName('account_search')[0].value = this.getAttribute('data-title');
                    box.style.display = 'none';
                };

                box.appendChild(row);
            }

            box.style.display = 'block';
        }
    };

    xhr.open(
        'GET',
        'search_accounts.php?q=' + encodeURIComponent(q),
        true
    );
    xhr.send();
}
</script>

</head>
<body>

<div class="container">

    <div class="header">
        <h1>ERP Voucher Entry Portal</h1>
    </div>

    <div class="form-section">

        <?php if($msg!=""){ ?>
            <div class="message <?php echo htmlspecialchars($type); ?>">
                <?php echo htmlspecialchars($msg); ?>
            </div>
        <?php } ?>

        <form action="send_voucher.php" method="post">

            <div class="menu-buttons">
                <button type="button" class="cash-receipt" onclick="setCashReceipt()">
                    Cash Receipt
                </button>

                <button type="button" class="cash-payment" onclick="setCashPayment()">
                    Cash Payment
                </button>

                <button type="button" class="jv-btn" onclick="setJV()">
                    Journal Voucher
                </button>
            </div>

            <div class="form-group">
                <label>Book ID</label>
                <input type="text" name="book_id" required>
            </div>

            <div class="form-group">
                <label>Voucher Type</label>
                <select name="voucher_type" required>
                    <option value="">Select Voucher Type</option>
                    <option value="payment">Payment</option>
                    <option value="receipt">Receipt</option>
                    <option value="jv">JV</option>
                </select>
            </div>

            <div class="form-group">
                <label>Voucher Date (DD-MM-YYYY)</label>
                <input type="text" name="voucher_date" placeholder="13-06-2026" required>
            </div>
            
            <div class="form-group">
                <label>Search Account</label>
                <input type="text"
                    name="account_search"
                    onkeyup="searchAccount(); "
                    autocomplete="off"
                    placeholder="Type account name...">
            
                <div id="searchResults" class="search-results"></div>
            </div>
            
            <div class="form-group">
                <label>Account Code</label>
                <input type="text" name="account_id" required readonly>
            </div>

            <div class="form-group">
                <label>Narration</label>
                <input type="text" name="narration">
            </div>

            <div class="form-group">
                <label>Reference</label>
                <input type="text" name="reference">
            </div>

            <div class="form-group">
                <label>Amount</label>
                <input type="number" step="0.01" name="amount" required>
            </div>

            <div class="form-group">
                <label>Remarks</label>
                <textarea name="remarks"></textarea>
            </div>

            <button type="submit" class="submit-btn">
                Submit Voucher
            </button>

        </form>

    </div>

</div>

</body>
</html>