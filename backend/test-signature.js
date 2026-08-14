// test-signature.js
// File sementara untuk mencoba signatureScanner secara manual lewat terminal.
// File ini akan kita hapus/pindahkan nanti setelah API endpoint jadi.

const { scanFile } = require("./src/services/signature/signatureScanner");

console.log("=== Testing file BERBAHAYA (sample-webshell.php) ===");
const resultWebshell = scanFile("./src/services/signature/__tests__/sample-webshell.php");
console.log(JSON.stringify(resultWebshell, null, 2));

console.log("\n=== Testing file AMAN (sample-benign.php) ===");
const resultBenign = scanFile("./src/services/signature/__tests__/sample-benign.php");
console.log(JSON.stringify(resultBenign, null, 2));