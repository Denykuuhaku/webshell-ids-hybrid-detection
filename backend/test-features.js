const fs = require("fs");
const { extractFeatures } = require("./src/services/ml/featureExtractor");

const webshellContent = fs.readFileSync(
  "./src/services/signature/__tests__/sample-webshell.php",
  "utf-8"
);
const benignContent = fs.readFileSync(
  "./src/services/signature/__tests__/sample-benign.php",
  "utf-8"
);

console.log("=== Fitur file BERBAHAYA (sample-webshell.php) ===");
console.log(extractFeatures(webshellContent));

console.log("\n=== Fitur file AMAN (sample-benign.php) ===");
console.log(extractFeatures(benignContent));
