// detectionRoutes.js
// Mendefinisikan endpoint API yang tersedia.

const express               = require("express");
const multer                = require("multer");
const path                  = require("path");
const { detectFile, getLogs } = require("../controllers/detectionController");

const router = express.Router();

// Konfigurasi multer: simpan file ke folder uploads/
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    cb(null, path.join(__dirname, "../../uploads"));
  },
  filename: (req, file, cb) => {
    // Beri nama unik: timestamp + nama asli (hindari tabrakan nama file)
    const unique = Date.now() + "-" + file.originalname;
    cb(null, unique);
  },
});

const upload = multer({ storage });

// POST /api/detect  → upload + scan file
router.post("/detect", upload.single("file"), detectFile);

// GET  /api/logs    → ambil riwayat hasil deteksi
router.get("/logs", getLogs);

// GET  /api/health  → cek apakah server hidup (berguna untuk debugging)
router.get("/health", (req, res) => {
  res.json({
    success: true,
    message: "Webshell IDS API berjalan normal",
    timestamp: new Date().toISOString(),
  });
});

module.exports = router;
