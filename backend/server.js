require("dotenv").config();
const app               = require("./src/app");
const { startAutoScanner } = require("./src/services/scanner/autoScanner");

const PORT = process.env.PORT || 3000;

app.listen(PORT, () => {
  console.log("╔══════════════════════════════════════╗");
  console.log("║   Webshell IDS Server — AKTIF        ║");
  console.log(`║   http://localhost:${PORT}               ║`);
  console.log("╚══════════════════════════════════════╝");
  console.log(`\n[INFO] Upload endpoint : POST /api/detect`);
  console.log(`[INFO] Log endpoint    : GET  /api/logs`);
  console.log(`[INFO] Health check    : GET  /api/health\n`);

  // Mulai auto scanner setelah server siap
  startAutoScanner();
});
