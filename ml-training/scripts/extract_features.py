"""
extract_features.py
Membaca semua file PHP dari folder webshell dan normal (benign),
mengekstrak 3 fitur (dangerous_function_count, file_length, entropy),
lalu menyimpan hasilnya ke file CSV untuk training model.
"""

import os
import math
import pandas as pd

# ===== KONFIGURASI PATH =====
BASE_DIR     = "./dataset/php-webshell/cleaned_dataset"
WEBSHELL_DIR = os.path.join(BASE_DIR, "webshell")
BENIGN_DIR   = os.path.join(BASE_DIR, "normal")
OUTPUT_CSV   = "./dataset/features.csv"

# Fungsi berbahaya yang dicari (sama persis dengan patterns.js di Node.js)
DANGEROUS_FUNCTIONS = [
    "eval", "base64_decode", "shell_exec",
    "system", "passthru", "exec"
]

def calculate_entropy(content):
    """Menghitung Shannon Entropy dari string konten file."""
    if len(content) == 0:
        return 0.0
    frequency = {}
    for char in content:
        frequency[char] = frequency.get(char, 0) + 1
    total = len(content)
    entropy = 0.0
    for count in frequency.values():
        p = count / total
        entropy -= p * math.log2(p)
    return round(entropy, 4)

def count_dangerous_functions(content):
    """Menghitung jumlah kemunculan fungsi-fungsi berbahaya."""
    content_lower = content.lower()
    total = 0
    for func in DANGEROUS_FUNCTIONS:
        total += content_lower.count(func + "(")
    return total

def extract_from_file(filepath):
    """Membaca satu file dan mengekstrak 3 fitur."""
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        return {
            "dangerous_function_count": count_dangerous_functions(content),
            "file_length": len(content),
            "entropy": calculate_entropy(content),
        }
    except Exception as e:
        print(f"  [SKIP] {os.path.basename(filepath)}: {e}")
        return None

def process_directory(directory, label, label_name):
    """Memproses semua file .php di folder, beri label."""
    records = []
    if not os.path.exists(directory):
        print(f"[ERROR] Folder tidak ditemukan: {directory}")
        return records

    files = [f for f in os.listdir(directory) if f.endswith(".php")]
    print(f"[INFO] Memproses {len(files)} file PHP dari folder '{label_name}' (label={label})...")

    skipped = 0
    for filename in files:
        filepath = os.path.join(directory, filename)
        features = extract_from_file(filepath)
        if features:
            features["label"]    = label
            features["filename"] = filename
            records.append(features)
        else:
            skipped += 1

    print(f"[INFO] Berhasil: {len(records)} file | Dilewati: {skipped} file")
    return records

if __name__ == "__main__":
    print("=" * 50)
    print("  EKSTRAKSI FITUR DATASET PHP WEBSHELL")
    print("=" * 50)

    all_records = []
    all_records += process_directory(WEBSHELL_DIR, label=1, label_name="webshell")
    all_records += process_directory(BENIGN_DIR,   label=0, label_name="normal")

    if len(all_records) == 0:
        print("\n[ERROR] Tidak ada data. Cek path folder dataset.")
    else:
        df = pd.DataFrame(all_records)

        # Simpan ke CSV
        os.makedirs(os.path.dirname(OUTPUT_CSV), exist_ok=True)
        df.to_csv(OUTPUT_CSV, index=False)

        print(f"\n{'=' * 50}")
        print(f"  SELESAI — {len(all_records)} file diproses")
        print(f"  Hasil disimpan ke: {OUTPUT_CSV}")
        print(f"{'=' * 50}")
        print(f"\nDistribusi label:")
        print(df["label"].value_counts().rename({1: "Webshell (1)", 0: "Normal/Benign (0)"}))
        print(f"\nStatistik fitur:")
        print(df[["dangerous_function_count", "file_length", "entropy"]].describe())
        print(f"\nContoh 3 baris pertama (webshell):")
        print(df[df["label"]==1].head(3).to_string())
        print(f"\nContoh 3 baris pertama (normal):")
        print(df[df["label"]==0].head(3).to_string())
