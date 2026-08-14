// patterns.js
// Daftar pola/signature fungsi-fungsi berbahaya yang umum ditemukan pada webshell PHP.
// Setiap pola disertai nama fungsi, regex untuk pencocokan, dan tingkat bahaya (severity)
// supaya mudah dilacak fungsi mana yang terdeteksi saat pelaporan hasil.

const DANGEROUS_PATTERNS = [
  {
    name: "eval",
    regex: /\beval\s*\(/gi,
    description: "Mengeksekusi string sebagai kode PHP secara langsung",
  },
  {
    name: "base64_decode",
    regex: /\bbase64_decode\s*\(/gi,
    description: "Sering dipakai untuk menyembunyikan (encode) payload berbahaya",
  },
  {
    name: "shell_exec",
    regex: /\bshell_exec\s*\(/gi,
    description: "Menjalankan perintah shell/sistem operasi dari PHP",
  },
  {
    name: "system",
    regex: /\bsystem\s*\(/gi,
    description: "Menjalankan perintah sistem operasi dan menampilkan outputnya",
  },
  {
    name: "passthru",
    regex: /\bpassthru\s*\(/gi,
    description: "Menjalankan perintah sistem dan mengirim output mentah langsung",
  },
  {
    name: "exec",
    regex: /\bexec\s*\(/gi,
    description: "Menjalankan perintah eksternal sistem operasi",
  },
];

module.exports = DANGEROUS_PATTERNS;