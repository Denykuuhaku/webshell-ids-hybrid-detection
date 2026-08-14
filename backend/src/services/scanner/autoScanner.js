// autoScanner.js
// Komponen Auto Scanner: memantau folder /uploads secara real-time
// menggunakan chokidar, lalu otomatis menjalankan detection engine
// pada setiap file PHP baru yang masuk.

const chokidar = require("chokidar");
const path     = require("path");
const fs       = require("fs");
const { runDetection } = require("../detectionEngine");

const UPLOADS_DIR = path.join(__dirname, "../../../uploads");
const LOG_PATH    = path.join(__dirname, "../../../logs/detection.log");

/**
 * Menyimpan satu hasil deteksi ke log file.
 * Format: satu baris = satu JSON object (JSON Lines format)
 */
function appendToLog(result) {
  const line = JSON.stringify(result) + "\n";
  fs.appendFileSync(LOG_PATH, line, "utf-8");
}

/**
 * Memulai Auto Scanner.
 * Dipanggil sekali saat server pertama kali nyala.
 */
function startAutoScanner() {
  // Pastikan folder uploads ada
  if (!fs.existsSync(UPLOADS_DIR)) {
    fs.mkdirSync(UPLOADS_DIR, { recursive: true });
  }

  console.log(`[Auto Scanner] Memantau folder: ${UPLOADS_DIR}`);

  const watcher = chokidar.watch(UPLOADS_DIR, {
    // Opsi chokidar:
    persistent: true,         // tetap jalan selama server hidup
    ignoreInitial: true,      // abaikan file yang sudah ada saat server start
    awaitWriteFinish: {       // tunggu file selesai ditulis sebelum diproses
      stabilityThreshold: 500,  // ms file tidak berubah = dianggap selesai
      pollInterval: 100,
    },
  });

  // Event: file baru terdeteksi di folder uploads
  watcher.on("add", async (filePath) => {
    const filename = path.basename(filePath);
    const ext      = path.extname(filename).toLowerCase();

    // Hanya proses file .php (sesuai batasan masalah proposal)
    if (ext !== ".php") {
      console.log(`[Auto Scanner] Dilewati (bukan .php): ${filename}`);
      return;
    }

    console.log(`[Auto Scanner] File baru terdeteksi: ${filename}`);

    try {
      const result = await runDetection(filePath, filename);

      // Tambahkan penanda bahwa ini hasil dari auto scanner
      result.source = "auto-scanner";

      appendToLog(result);

      // Tampilkan ringkasan di console server
      const status = result.hybrid.detected ? "⚠️  WEBSHELL" : "✅ AMAN";
      console.log(`[Auto Scanner] ${status} — ${filename}`);
      console.log(`[Auto Scanner] Sumber: ${result.hybrid.source} | ` +
                  `Entropy: ${result.features.entropy} | ` +
                  `DFC: ${result.features.dangerousFunctionCount}`);

    } catch (error) {
      console.error(`[Auto Scanner] Error saat memproses ${filename}:`, error.message);
    }
  });

  watcher.on("error", (error) => {
    console.error("[Auto Scanner] Watcher error:", error);
  });

  return watcher;
}

module.exports = { startAutoScanner };
