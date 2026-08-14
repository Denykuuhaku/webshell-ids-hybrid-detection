// detectionEngine.js
// Pipeline deteksi hybrid: menjalankan Signature Scanner dan ML Classifier
// secara berurutan, lalu menggabungkan hasilnya menjadi keputusan final.

const fs                        = require("fs");
const { scanFile, scanContent } = require("./signature/signatureScanner");
const { extractFeatures }       = require("./ml/featureExtractor");
const { classifyWithML }        = require("./ml/mlClassifier");

/**
 * Menjalankan pipeline deteksi hybrid pada sebuah file PHP.
 * Kedua lapis (signature + ML) selalu dijalankan untuk mendukung
 * evaluasi 3 skenario: Signature Only, ML Only, dan Hybrid.
 *
 * @param {string} filePath - path lengkap file PHP di disk
 * @param {string} filename - nama file asli (untuk logging)
 * @returns {Promise<object>} hasil deteksi lengkap
 */
async function runDetection(filePath, filename) {
  // Baca konten file sekali, dipakai bersama oleh semua komponen
  const fileContent = fs.readFileSync(filePath, "utf-8");

  // ── LAPIS 1: Signature-Based Scanner ──────────────────────────────
  const signatureResult = scanContent(fileContent);

  // ── LAPIS 2: Feature Extraction + ML Classifier ───────────────────
  const features  = extractFeatures(fileContent);
  const mlResult  = await classifyWithML(
    features.dangerousFunctionCount,
    features.fileLength,
    features.entropy
  );

  // ── KEPUTUSAN HYBRID ──────────────────────────────────────────────
  // File dinyatakan WEBSHELL jika SALAH SATU atau KEDUA lapis mendeteksinya.
  // Ini prinsip "defense-in-depth" — lebih baik false positive
  // daripada false negative (melewatkan webshell sungguhan).
  const hybridDetected =
    signatureResult.detected || mlResult.prediction === 1;

  const hybridLabel = hybridDetected ? "WEBSHELL" : "AMAN";

  // Tentukan sumber deteksi untuk transparansi hasil
  let detectionSource = "TIDAK TERDETEKSI";
  if (signatureResult.detected && mlResult.prediction === 1) {
    detectionSource = "SIGNATURE + ML";
  } else if (signatureResult.detected) {
    detectionSource = "SIGNATURE";
  } else if (mlResult.prediction === 1) {
    detectionSource = "ML";
  }

  return {
    filename,
    timestamp: new Date().toISOString(),

    // Hasil gabungan (Hybrid)
    hybrid: {
      detected: hybridDetected,
      label:    hybridLabel,
      source:   detectionSource,
    },

    // Hasil Lapis 1 (untuk skenario Signature Only)
    signature: {
      detected:              signatureResult.detected,
      label:                 signatureResult.detected ? "WEBSHELL" : "AMAN",
      totalDangerousFunctions: signatureResult.totalDangerousFunctions,
      matches:               signatureResult.matches,
    },

    // Hasil Lapis 2 (untuk skenario ML Only)
    ml: {
      detected:    mlResult.prediction === 1,
      label:       mlResult.label,
      probability: mlResult.probability,
    },

    // Fitur yang diekstrak (untuk transparansi)
    features: {
      dangerousFunctionCount: features.dangerousFunctionCount,
      fileLength:             features.fileLength,
      entropy:                features.entropy,
    },
  };
}

module.exports = { runDetection };
