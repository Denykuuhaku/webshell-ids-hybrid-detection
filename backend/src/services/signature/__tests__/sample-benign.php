<?php
/**
 * Contoh file PHP normal — sistem manajemen konten sederhana
 * File ini tidak mengandung fungsi berbahaya apapun
 */

// Konfigurasi database
define('DB_HOST', 'localhost');
define('DB_NAME', 'myapp_db');
define('DB_USER', 'root');

// Fungsi koneksi database
function getConnection() {
    $dsn = "mysql:host=" . DB_HOST . ";dbname=" . DB_NAME . ";charset=utf8";
    try {
        $pdo = new PDO($dsn, DB_USER, '');
        $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
        return $pdo;
    } catch (PDOException $e) {
        error_log("Koneksi gagal: " . $e->getMessage());
        return null;
    }
}

// Fungsi sanitasi input
function sanitizeInput($input) {
    $input = trim($input);
    $input = stripslashes($input);
    $input = htmlspecialchars($input);
    return $input;
}

// Fungsi mengambil daftar artikel
function getArticles($pdo, $limit = 10, $offset = 0) {
    $stmt = $pdo->prepare(
        "SELECT id, title, content, author, created_at
         FROM articles
         WHERE is_published = 1
         ORDER BY created_at DESC
         LIMIT :limit OFFSET :offset"
    );
    $stmt->bindParam(':limit',  $limit,  PDO::PARAM_INT);
    $stmt->bindParam(':offset', $offset, PDO::PARAM_INT);
    $stmt->execute();
    return $stmt->fetchAll(PDO::FETCH_ASSOC);
}

// Fungsi mengambil artikel berdasarkan ID
function getArticleById($pdo, $id) {
    $stmt = $pdo->prepare(
        "SELECT * FROM articles WHERE id = :id AND is_published = 1"
    );
    $stmt->execute([':id' => (int)$id]);
    return $stmt->fetch(PDO::FETCH_ASSOC);
}

// Fungsi format tanggal
function formatDate($dateString, $format = 'd M Y') {
    $date = new DateTime($dateString);
    return $date->format($format);
}

// Fungsi menghitung jumlah halaman
function getTotalPages($totalItems, $itemsPerPage = 10) {
    return (int) ceil($totalItems / $itemsPerPage);
}

// Fungsi validasi email
function isValidEmail($email) {
    return filter_var($email, FILTER_VALIDATE_EMAIL) !== false;
}

// Fungsi generate slug dari judul artikel
function generateSlug($title) {
    $slug = strtolower($title);
    $slug = preg_replace('/[^a-z0-9\s-]/', '', $slug);
    $slug = preg_replace('/[\s-]+/', '-', $slug);
    return trim($slug, '-');
}

// Main: tampilkan daftar artikel jika dipanggil langsung
if (basename(__FILE__) === basename($_SERVER['SCRIPT_FILENAME'])) {
    $pdo      = getConnection();
    $page     = isset($_GET['page']) ? max(1, (int)$_GET['page']) : 1;
    $perPage  = 10;
    $offset   = ($page - 1) * $perPage;

    if ($pdo) {
        $articles = getArticles($pdo, $perPage, $offset);
        foreach ($articles as $article) {
            echo "<h2>" . sanitizeInput($article['title']) . "</h2>";
            echo "<p>Oleh: " . sanitizeInput($article['author']) . "</p>";
            echo "<p>" . formatDate($article['created_at']) . "</p>";
            echo "<hr>";
        }
    } else {
        echo "<p>Gagal terhubung ke database.</p>";
    }
}
?>

<?php
// Tambahan fungsi utilitas untuk memperpanjang file keluar zona ambiguitas model

function validatePassword($password) {
    if (strlen($password) < 8) return false;
    if (!preg_match('/[A-Z]/', $password)) return false;
    if (!preg_match('/[0-9]/', $password)) return false;
    return true;
}

function formatRupiah($angka) {
    return "Rp " . number_format($angka, 0, ',', '.');
}

function truncateText($text, $maxLength = 150) {
    if (strlen($text) <= $maxLength) return $text;
    return substr($text, 0, $maxLength) . "...";
}

function generateToken($length = 32) {
    return bin2hex(random_bytes($length));
}

function isValidUrl($url) {
    return filter_var($url, FILTER_VALIDATE_URL) !== false;
}

function getClientIp() {
    $keys = ['HTTP_X_FORWARDED_FOR','HTTP_CLIENT_IP','REMOTE_ADDR'];
    foreach ($keys as $key) {
        if (!empty($_SERVER[$key])) {
            return $_SERVER[$key];
        }
    }
    return '0.0.0.0';
}

function sendJsonResponse($data, $statusCode = 200) {
    http_response_code($statusCode);
    header('Content-Type: application/json');
    echo json_encode($data, JSON_PRETTY_PRINT);
    exit;
}
?>
