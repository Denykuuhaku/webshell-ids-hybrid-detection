// signatureScanner.js
// Modul untuk memindai konten file PHP dan mencocokkannya dengan daftar pola berbahaya.

const fs = require("fs");
const DANGEROUS_PATTERNS = require("./patterns");

/**
 * Memindai isi sebuah file (dalam bentuk string konten) terhadap daftar pola berbahaya.
 * @param {string} fileContent - isi file PHP dalam bentuk teks
 * @returns {object} hasil pemindaian: { detected: boolean, matches: [...] }
 */
function scanContent(fileContent) {
  const matches = [];

  for (const pattern of DANGEROUS_PATTERNS) {
    const found = fileContent.match(pattern.regex);
    if (found && found.length > 0) {
      matches.push({
        function: pattern.name,
        description: pattern.description,
        occurrences: found.length, // berapa kali pola ini muncul di file
      });
    }
  }

  return {
    detected: matches.length > 0,
    totalDangerousFunctions: matches.reduce((sum, m) => sum + m.occurrences, 0),
    matches: matches,
  };
}

/**
 * Memindai file PHP berdasarkan path/lokasi file di disk.
 * @param {string} filePath - lokasi file, contoh: "uploads/test.php"
 * @returns {object} hasil pemindaian (sama seperti scanContent)
 */
function scanFile(filePath) {
  const content = fs.readFileSync(filePath, "utf-8");
  return scanContent(content);
}

module.exports = {
  scanContent,
  scanFile,
};