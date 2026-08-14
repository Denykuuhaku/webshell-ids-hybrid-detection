const { classifyWithML } = require("./src/services/ml/mlClassifier");

async function runTest() {
  console.log("=== Test Integrasi Node.js → Python ML ===\n");

  console.log("Test 1 — File WEBSHELL (dangerous=3, length=9622, entropy=5.0102)");
  const result1 = await classifyWithML(3, 9622, 5.0102);
  console.log(JSON.stringify(result1, null, 2));

  console.log("\nTest 2 — File AMAN (dangerous=0, length=11980, entropy=4.6510)");
  const result2 = await classifyWithML(0, 11980, 4.6510);
  console.log(JSON.stringify(result2, null, 2));

  console.log("\nTest 3 — File AMBIGU (dangerous=0, length=534, entropy=5.369)");
  const result3 = await classifyWithML(0, 534, 5.369);
  console.log(JSON.stringify(result3, null, 2));
}

runTest().catch(console.error);
