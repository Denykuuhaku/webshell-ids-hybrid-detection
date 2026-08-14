"""
evaluate_cicids.py
Mengevaluasi model Decision Tree pada dataset CICIDS2017
subset Web Attacks (Thursday) untuk evaluasi IDS
level trafik jaringan.
"""

import os
import pandas as pd
import numpy as np
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score, precision_score,
    recall_score, f1_score, confusion_matrix,
    classification_report
)

# ===== KONFIGURASI =====
CSV_PATH   = "./dataset/cicids2017/Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv"
OUTPUT_DIR = "./evaluation_results"
RANDOM_STATE = 42

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Label kelas yang ada di file Thursday (Web Attacks)
WEB_ATTACK_LABELS = [
    "Web Attack – Brute Force",
    "Web Attack – XSS",
    "Web Attack – Sql Injection",
]

def load_and_prepare(csv_path):
    """Muat CSV, bersihkan, label binary (0=BENIGN, 1=ATTACK)."""
    print("[INFO] Membaca file CSV... (mungkin butuh beberapa detik)")
    df = pd.read_csv(csv_path, encoding="utf-8", low_memory=False)

    # Bersihkan nama kolom (hapus spasi di awal/akhir)
    df.columns = df.columns.str.strip()

    # Cek nama kolom label
    label_col = None
    for col in df.columns:
        if "label" in col.lower():
            label_col = col
            break
    if label_col is None:
        raise ValueError("Kolom label tidak ditemukan!")

    print(f"[INFO] Kolom label: '{label_col}'")
    print(f"[INFO] Total baris: {len(df)}")
    print(f"\n[INFO] Distribusi label asli:")
    print(df[label_col].value_counts())

    # Filter: hanya ambil BENIGN dan Web Attacks
    mask = (df[label_col] == "BENIGN") | \
           (df[label_col].str.contains("Web Attack", na=False))
    df = df[mask].copy()
    print(f"\n[INFO] Setelah filter Web Attacks + BENIGN: {len(df)} baris")

    # Buat label binary: 0=BENIGN, 1=Web Attack
    df["label_binary"] = df[label_col].apply(
        lambda x: 0 if x == "BENIGN" else 1
    )

    # Hapus kolom non-numerik dan kolom label
    drop_cols = [label_col, "label_binary"]
    for col in df.columns:
        if df[col].dtype == object:
            drop_cols.append(col)
    drop_cols = list(set(drop_cols))

    X = df.drop(columns=drop_cols, errors="ignore")
    y = df["label_binary"]

    # Bersihkan: ganti inf dan NaN dengan 0
    X = X.replace([np.inf, -np.inf], np.nan)
    X = X.fillna(0)

    # Pastikan semua kolom numerik
    X = X.select_dtypes(include=[np.number])

    print(f"\n[INFO] Jumlah fitur: {X.shape[1]}")
    print(f"[INFO] Distribusi label binary:")
    print(f"       BENIGN (0)     : {(y==0).sum()}")
    print(f"       Web Attack (1) : {(y==1).sum()}")

    return X, y

def evaluate(name, y_true, y_pred):
    acc  = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, zero_division=0)
    rec  = recall_score(y_true, y_pred, zero_division=0)
    f1   = f1_score(y_true, y_pred, zero_division=0)
    cm   = confusion_matrix(y_true, y_pred)

    print(f"\n{'='*50}")
    print(f"  {name}")
    print(f"{'='*50}")
    print(f"  Accuracy  : {acc:.4f}  ({acc*100:.2f}%)")
    print(f"  Precision : {prec:.4f}  ({prec*100:.2f}%)")
    print(f"  Recall    : {rec:.4f}  ({rec*100:.2f}%)")
    print(f"  F1-Score  : {f1:.4f}  ({f1*100:.2f}%)")
    print(f"\n  Confusion Matrix:")
    print(f"  ┌──────────────────────────┐")
    print(f"  │ TN={cm[0][0]:>5}  │  FP={cm[0][1]:>5} │")
    print(f"  │ FN={cm[1][0]:>5}  │  TP={cm[1][1]:>5} │")
    print(f"  └──────────────────────────┘")

    # Simpan confusion matrix sebagai gambar
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax,
                xticklabels=["Pred: BENIGN", "Pred: Attack"],
                yticklabels=["Aktual: BENIGN", "Aktual: Attack"])
    ax.set_title(f"Confusion Matrix\n{name}", fontsize=11)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/cm_cicids_{name.lower().replace(' ','_')}.png",
                dpi=150)
    plt.close()

    return {"scenario": name, "accuracy": acc, "precision": prec,
            "recall": rec, "f1": f1,
            "TN": cm[0][0], "FP": cm[0][1],
            "FN": cm[1][0], "TP": cm[1][1]}

if __name__ == "__main__":
    print("=" * 50)
    print("  EVALUASI CICIDS2017 — WEB ATTACKS")
    print("=" * 50)

    if not os.path.exists(CSV_PATH):
        print(f"[ERROR] File tidak ditemukan: {CSV_PATH}")
        print("        Unduh dulu file Wednesday-workingHours.pcap_ISCX.csv")
        exit(1)

    # ── 1. Load dan siapkan data ──
    X, y = load_and_prepare(CSV_PATH)

    # ── 2. Split 80:20 ──
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2,
        random_state=RANDOM_STATE, stratify=y
    )
    print(f"\n[INFO] Data training : {len(X_train)} sampel")
    print(f"[INFO] Data testing  : {len(X_test)} sampel")

    # ── 3. Training Decision Tree ──
    print("\n[INFO] Melatih Decision Tree pada fitur trafik jaringan...")
    dt = DecisionTreeClassifier(random_state=RANDOM_STATE)
    dt.fit(X_train, y_train)
    print("[INFO] Training selesai.")

    # ── 4. Evaluasi ──
    y_pred = dt.predict(X_test)
    results = []
    results.append(evaluate("Decision Tree - CICIDS2017", y_test, y_pred))

    # ── 5. Simpan hasil ──
    summary_df = pd.DataFrame(results)
    out_path = f"{OUTPUT_DIR}/summary_cicids.csv"
    summary_df.to_csv(out_path, index=False)
    print(f"\n[INFO] Hasil disimpan ke: {out_path}")

    # ── 6. Ringkasan untuk skripsi ──
    print(f"\n{'='*50}")
    print(f"  RINGKASAN HASIL CICIDS2017")
    print(f"{'='*50}")
    for r in results:
        print(f"  Accuracy  : {r['accuracy']*100:.2f}%")
        print(f"  Precision : {r['precision']*100:.2f}%")
        print(f"  Recall    : {r['recall']*100:.2f}%")
        print(f"  F1-Score  : {r['f1']*100:.2f}%")

    print(f"\n  Perbandingan dengan Rodríguez et al. (2022):")
    print(f"  Rodríguez et al. melaporkan F1 > 0.999 pada CICIDS2017")
    print(f"  menggunakan Decision Tree (J48) dengan semua fitur.")
    print(f"  Hasil kita: F1 = {results[0]['f1']:.4f}")
    print(f"\n[SELESAI]")
