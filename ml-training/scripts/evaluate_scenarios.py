"""
evaluate_scenarios.py
Mengevaluasi sistem IDS dalam 3 skenario:
1. Signature-Based Only
2. Machine Learning Only
3. Hybrid (Signature + ML)

Menggunakan data uji (20%) dari dataset features.csv
"""

import os
import re
import math
import pandas as pd
import joblib
import matplotlib
matplotlib.use("Agg")  # non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, precision_score,
    recall_score, f1_score, confusion_matrix
)

# ===== KONFIGURASI =====
FEATURES_CSV  = "./dataset/features.csv"
MODEL_PATH    = "./models/model.pkl"
WEBSHELL_DIR  = "./dataset/php-webshell/cleaned_dataset/webshell"
BENIGN_DIR    = "./dataset/php-webshell/cleaned_dataset/normal"
OUTPUT_DIR    = "./evaluation_results"
RANDOM_STATE  = 42

DANGEROUS_FUNCTIONS = [
    "eval", "base64_decode", "shell_exec",
    "system", "passthru", "exec"
]

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ───────────────────────────────────────────
def count_dangerous_functions(content):
    content_lower = content.lower()
    total = 0
    for func in DANGEROUS_FUNCTIONS:
        total += content_lower.count(func + "(")
    return total

def signature_predict(content):
    """Prediksi signature-based: 1 jika ada fungsi berbahaya, 0 jika tidak."""
    return 1 if count_dangerous_functions(content) > 0 else 0

def print_metrics(name, y_true, y_pred):
    acc  = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, zero_division=0)
    rec  = recall_score(y_true, y_pred, zero_division=0)
    f1   = f1_score(y_true, y_pred, zero_division=0)
    cm   = confusion_matrix(y_true, y_pred)

    print(f"\n{'='*50}")
    print(f"  SKENARIO: {name}")
    print(f"{'='*50}")
    print(f"  Accuracy  : {acc:.4f}  ({acc*100:.2f}%)")
    print(f"  Precision : {prec:.4f}  ({prec*100:.2f}%)")
    print(f"  Recall    : {rec:.4f}  ({rec*100:.2f}%)")
    print(f"  F1-Score  : {f1:.4f}  ({f1*100:.2f}%)")
    print(f"\n  Confusion Matrix:")
    print(f"  ┌─────────────────────────┐")
    print(f"  │ TN={cm[0][0]:>4}  │  FP={cm[0][1]:>4} │")
    print(f"  │ FN={cm[1][0]:>4}  │  TP={cm[1][1]:>4} │")
    print(f"  └─────────────────────────┘")
    print(f"  TN=True Negative, FP=False Positive")
    print(f"  FN=False Negative, TP=True Positive")

    return {
        "scenario": name,
        "accuracy": acc, "precision": prec,
        "recall": rec, "f1": f1,
        "TN": cm[0][0], "FP": cm[0][1],
        "FN": cm[1][0], "TP": cm[1][1]
    }

def save_confusion_matrix(cm_data, name, filename):
    """Simpan visualisasi confusion matrix sebagai gambar."""
    cm = np.array([
        [cm_data["TN"], cm_data["FP"]],
        [cm_data["FN"], cm_data["TP"]]
    ])
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.heatmap(
        cm, annot=True, fmt="d", cmap="Blues", ax=ax,
        xticklabels=["Pred: Normal", "Pred: Webshell"],
        yticklabels=["Aktual: Normal", "Aktual: Webshell"]
    )
    ax.set_title(f"Confusion Matrix\n{name}", fontsize=12)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, filename), dpi=150)
    plt.close()
    print(f"  [Gambar] Disimpan: {OUTPUT_DIR}/{filename}")

# ───────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 50)
    print("  EVALUASI SISTEM IDS — 3 SKENARIO")
    print("=" * 50)

    # ── 1. Load features.csv ──
    print("\n[INFO] Memuat dataset fitur...")
    df = pd.read_csv(FEATURES_CSV)
    print(f"[INFO] Total data: {len(df)} sampel")

    # ── 2. Split data (sama persis dengan waktu training) ──
    X = df[["dangerous_function_count", "file_length", "entropy"]]
    y = df["label"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2,
        random_state=RANDOM_STATE, stratify=y
    )
    print(f"[INFO] Data uji: {len(X_test)} sampel")
    print(f"[INFO] Distribusi data uji:")
    print(f"       Webshell: {y_test.sum()} sampel")
    print(f"       Normal  : {(y_test==0).sum()} sampel")

    # ── 3. Ambil filename data uji untuk signature scanner ──
    df_test   = df.loc[X_test.index].copy()
    filenames = df_test["filename"].tolist()
    labels    = df_test["label"].tolist()

    # ── 4. Load model ML ──
    print("\n[INFO] Memuat model ML...")
    model = joblib.load(MODEL_PATH)

    # ══════════════════════════════════════
    # SKENARIO 1: Signature-Based Only
    # ══════════════════════════════════════
    print("\n[INFO] Menjalankan Skenario 1: Signature-Based Only...")
    sig_preds = []

    for i, row in df_test.iterrows():
        filename = row["filename"]
        label    = row["label"]

        # Cari file di folder webshell atau normal
        webshell_path = os.path.join(WEBSHELL_DIR, filename)
        benign_path   = os.path.join(BENIGN_DIR,   filename)

        if os.path.exists(webshell_path):
            filepath = webshell_path
        elif os.path.exists(benign_path):
            filepath = benign_path
        else:
            # File tidak ditemukan — pakai DFC dari CSV sebagai fallback
            sig_preds.append(1 if row["dangerous_function_count"] > 0 else 0)
            continue

        try:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            sig_preds.append(signature_predict(content))
        except Exception:
            sig_preds.append(1 if row["dangerous_function_count"] > 0 else 0)

    results = []
    r1 = print_metrics("Signature-Based Only", labels, sig_preds)
    results.append(r1)
    save_confusion_matrix(r1, "Signature-Based Only", "cm_signature.png")

    # ══════════════════════════════════════
    # SKENARIO 2: ML Only
    # ══════════════════════════════════════
    print("\n[INFO] Menjalankan Skenario 2: ML Only...")
    ml_preds = model.predict(X_test).tolist()

    r2 = print_metrics("ML Only (Decision Tree)", labels, ml_preds)
    results.append(r2)
    save_confusion_matrix(r2, "ML Only (Decision Tree)", "cm_ml.png")

    # ══════════════════════════════════════
    # SKENARIO 3: Hybrid
    # ══════════════════════════════════════
    print("\n[INFO] Menjalankan Skenario 3: Hybrid...")
    hybrid_preds = [
        1 if (sig_preds[i] == 1 or ml_preds[i] == 1) else 0
        for i in range(len(labels))
    ]

    r3 = print_metrics("Hybrid (Signature + ML)", labels, hybrid_preds)
    results.append(r3)
    save_confusion_matrix(r3, "Hybrid (Signature + ML)", "cm_hybrid.png")

    # ══════════════════════════════════════
    # RINGKASAN PERBANDINGAN
    # ══════════════════════════════════════
    print(f"\n{'='*50}")
    print(f"  RINGKASAN PERBANDINGAN 3 SKENARIO")
    print(f"{'='*50}")
    print(f"  {'Skenario':<25} {'Acc':>7} {'Prec':>7} {'Rec':>7} {'F1':>7}")
    print(f"  {'-'*55}")
    for r in results:
        print(f"  {r['scenario']:<25} "
              f"{r['accuracy']*100:>6.2f}% "
              f"{r['precision']*100:>6.2f}% "
              f"{r['recall']*100:>6.2f}% "
              f"{r['f1']*100:>6.2f}%")

    # ── Simpan ringkasan ke CSV ──
    summary_df = pd.DataFrame(results)
    summary_path = os.path.join(OUTPUT_DIR, "summary_results.csv")
    summary_df.to_csv(summary_path, index=False)
    print(f"\n[INFO] Ringkasan disimpan ke: {summary_path}")

    # ── Buat grafik perbandingan ──
    metrics   = ["accuracy", "precision", "recall", "f1"]
    scenarios = [r["scenario"] for r in results]
    fig, ax   = plt.subplots(figsize=(9, 5))
    x = np.arange(len(scenarios))
    width = 0.2
    colors = ["#4e79a7", "#f28e2b", "#e15759", "#76b7b2"]

    for i, metric in enumerate(metrics):
        vals = [r[metric] * 100 for r in results]
        bars = ax.bar(x + i * width, vals, width,
                      label=metric.capitalize(), color=colors[i])
        for bar in bars:
            ax.text(bar.get_x() + bar.get_width()/2,
                    bar.get_height() + 0.5,
                    f"{bar.get_height():.1f}",
                    ha="center", va="bottom", fontsize=8)

    ax.set_xlabel("Skenario")
    ax.set_ylabel("Nilai (%)")
    ax.set_title("Perbandingan Performa 3 Skenario Deteksi IDS")
    ax.set_xticks(x + width * 1.5)
    ax.set_xticklabels(scenarios, fontsize=9)
    ax.set_ylim(0, 115)
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    chart_path = os.path.join(OUTPUT_DIR, "comparison_chart.png")
    plt.savefig(chart_path, dpi=150)
    plt.close()
    print(f"[INFO] Grafik perbandingan disimpan ke: {chart_path}")
    print(f"\n[SELESAI] Semua hasil evaluasi tersimpan di: {OUTPUT_DIR}/")
