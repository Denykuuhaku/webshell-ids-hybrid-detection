// app.js
// Konfigurasi utama aplikasi Express.js

const express          = require("express");
const cors             = require("cors");
const path             = require("path");
const detectionRoutes  = require("./routes/detectionRoutes");

const app = express();

// Middleware: izinkan request dari frontend (HTML/JS di browser)
app.use(cors());

// Middleware: parse JSON body
app.use(express.json());

// Middleware: sajikan file statis frontend dari folder /frontend
app.use(express.static(path.join(__dirname, "../../frontend")));

// Daftarkan semua route API dengan prefix /api
app.use("/api", detectionRoutes);

// Route fallback: kalau URL tidak dikenali, kembalikan 404 JSON
app.use((req, res) => {
  res.status(404).json({
    success: false,
    error: `Endpoint tidak ditemukan: ${req.method} ${req.url}`,
  });
});

module.exports = app;
