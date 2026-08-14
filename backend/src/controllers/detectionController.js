// detectionController.js
// Menangani request HTTP dari frontend:
// menerima file upload, memanggil detection engine, mengembalikan hasil JSON.

const fs                = require("fs");
const path              = require("path");
const { runDetection }  = require("../services/detectionEngine");

/**
 * Handler untuk endpoint POST /api/detect
 * Menerima file PHP dari form upload, menjalankan deteksi, mengembalikan hasil.
 */
async function detectFile(req, res) {
  // Cek apakah ada file yang di-upload
  if (!req.file) {
    return res.status(400).json({
      success: false,
      error: "Tidak ada file yang di-upload. Pastikan field name adalah 'file'.",
    });
  }

  // Cek ekstensi file — hanya .php yang diizinkan (sesuai Batasan Masalah proposal)
  const ext = path.extname(req.file.originalname).toLowerCase();
  if (ext !== ".php") {
    // Hapus file yang sudah terlanjur tersimpan
    fs.unlinkSync(req.file.path);
    return res.status(400).json({
      success: false,
      error: `File harus berekstensi .php. File yang diterima: ${req.file.originalname}`,
    });
  }

  try {
    // Jalankan pipeline deteksi hybrid
    const result = await runDetection(req.file.path, req.file.originalname);

    // Simpan hasil ke log file
    appendToLog(result);

    return res.status(200).json({
      success: true,
      result,
    });
  } catch (error) {
    console.error("[Detection Error]", error.message);
    return res.status(500).json({
      success: false,
      error: `Terjadi kesalahan saat deteksi: ${error.message}`,
    });
  }
}

/**
 * Handler untuk endpoint GET /api/logs
 * Mengembalikan riwayat hasil deteksi dari log file.
 */
function getLogs(req, res) {
  const logPath = path.join(__dirname, "../../logs/detection.log");

  if (!fs.existsSync(logPath)) {
    return res.status(200).json({ success: true, logs: [] });
  }

  try {
    const raw  = fs.readFileSync(logPath, "utf-8").trim();
    if (!raw) return res.status(200).json({ success: true, logs: [] });

    // Setiap baris di log adalah satu JSON object
    const logs = raw
      .split("\n")
      .filter(Boolean)
      .map((line) => JSON.parse(line))
      .reverse(); // terbaru di atas

    return res.status(200).json({ success: true, logs });
  } catch (error) {
    return res.status(500).json({
      success: false,
      error: "Gagal membaca log file.",
    });
  }
}

/**
 * Menyimpan satu hasil deteksi ke log file (satu baris = satu JSON).
 */
function appendToLog(result) {
  const logPath = path.join(__dirname, "../../logs/detection.log");
  const line    = JSON.stringify(result) + "\n";
  fs.appendFileSync(logPath, line, "utf-8");
}

module.exports = { detectFile, getLogs };
