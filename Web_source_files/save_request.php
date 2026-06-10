
<?php

$customerCode = "";

if(isset($_POST['customer_code']))
{
    $customerCode = trim($_POST['customer_code']);
}

if($customerCode == "")
{
    die("Customer Code Missing");
}

$file = fopen("requests.txt", "w");

fwrite($file, $customerCode);

fclose($file);

?>

<!DOCTYPE html>
<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport"
      content="width=device-width, initial-scale=1.0">

<title>Processing Report</title>

<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600&display=swap"
      rel="stylesheet">

<style>

*
{
    margin:0;
    padding:0;
    box-sizing:border-box;
}

body
{
    font-family:'Poppins', sans-serif;

    min-height:100vh;

    background:
    linear-gradient(135deg,#0f172a,#111827,#2563eb);

    display:flex;
    justify-content:center;
    align-items:center;

    overflow:hidden;
}

.container
{
    width:90%;
    max-width:420px;

    background:rgba(255,255,255,0.12);

    backdrop-filter:blur(16px);

    border-radius:25px;

    padding:40px 30px;

    text-align:center;

    box-shadow:
    0 15px 45px rgba(0,0,0,0.35);
}

.circle
{
    width:90px;
    height:90px;

    margin:auto;

    border-radius:50%;

    border:6px solid rgba(255,255,255,0.2);

    border-top:6px solid #60a5fa;

    animation:spin 1s linear infinite;
}

@keyframes spin
{
    100%
    {
        transform:rotate(360deg);
    }
}

h1
{
    color:white;

    margin-top:30px;

    font-size:28px;
}

.counter
{
    color:#60a5fa;

    font-size:55px;

    font-weight:700;

    margin-top:20px;
}

.text
{
    color:#dbeafe;

    margin-top:15px;

    font-size:16px;

    line-height:28px;
}

</style>

<script>

var counter = 7;

function startCounter()
{
    document.getElementById("counter").innerHTML = counter;

    var timer = setInterval(function()
    {
        counter--;

        document.getElementById("counter").innerHTML = counter;

        if(counter <= 0)
        {
            clearInterval(timer);

            window.open(
                "https://ahsteellab.com/reports/led.pdf",
                "_blank"
            );

            window.location.href =
            "https://ahsteellab.com";

        }

    },1000);
}

</script>

</head>

<body onload="startCounter()">

<div class="container">

    <div class="circle"></div>

    <h1>Processing Report</h1>

    <div class="counter"
         id="counter">

         7

    </div>

    <div class="text">

        Please wait while your PDF report
        is being prepared.

    </div>

</div>

</body>

</html>
```
