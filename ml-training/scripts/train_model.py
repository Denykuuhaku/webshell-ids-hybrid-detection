"""
train_model.py
Membaca file CSV hasil ekstraksi fitur, melatih model Decision Tree dan Naive Bayes,
membandingkan performanya, lalu menyimpan model terbaik ke file .pkl
"""

import pandas as pd
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import (
    accuracy_score, precision_score,
    recall_score, f1_score, confusion_matrix
)

# ===== KONFIGURASI =====
FEATURES_CSV  = "./dataset/features.csv"
MODEL_OUTPUT  = "./models/model.pkl"
RANDOM_STATE  = 42    # angka seed supaya hasil training bisa direproduksi

def evaluate_model(name, model, X_test, y_test):
    """Menghitung dan menampilkan metrik evaluasi model."""
    y_pred = model.predict(X_test)
    acc  = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec  = recall_score(y_test, y_pred, zero_division=0)
    f1   = f1_score(y_test, y_pred, zero_division=0)
    cm   = confusion_matrix(y_test, y_pred)

    print(f"\n{'='*40}")
    print(f"  Model: {name}")
    print(f"{'='*40}")
    print(f"  Accuracy  : {acc:.4f}  ({acc*100:.2f}%)")
    print(f"  Precision : {prec:.4f}")
    print(f"  Recall    : {rec:.4f}")
    print(f"  F1-Score  : {f1:.4f}")
    print(f"\n  Confusion Matrix:")
    print(f"  TN={cm[0][0]}  FP={cm[0][1]}")
    print(f"  FN={cm[1][0]}  TP={cm[1][1]}")

    return {"name": name, "model": model, "accuracy": acc, "f1": f1}

if __name__ == "__main__":
    # === 1. Load dataset ===
    print("[INFO] Membaca dataset fitur...")
    if not os.path.exists(FEATURES_CSV):
        print(f"[ERROR] File tidak ditemukan: {FEATURES_CSV}")
        print("        Jalankan extract_features.py terlebih dahulu.")
        exit(1)

    df = pd.read_csv(FEATURES_CSV)
    print(f"[INFO] Total data: {len(df)} baris")
    print(f"[INFO] Distribusi label:\n{df['label'].value_counts()}")

    # === 2. Pisahkan fitur (X) dan label (y) ===
    X = df[["dangerous_function_count", "file_length", "entropy"]]
    y = df["label"]

    # === 3. Split data: 80% training, 20% testing ===
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )
    print(f"\n[INFO] Data training : {len(X_train)} sampel")
    print(f"[INFO] Data testing  : {len(X_test)} sampel")

    # === 4. Training kedua model ===
    print("\n[INFO] Melatih model Decision Tree...")
    dt_model = DecisionTreeClassifier(random_state=RANDOM_STATE)
    dt_model.fit(X_train, y_train)

    print("[INFO] Melatih model Naive Bayes...")
    nb_model = GaussianNB()
    nb_model.fit(X_train, y_train)

    # === 5. Evaluasi keduanya ===
    print("\n=== HASIL EVALUASI ===")
    results = []
    results.append(evaluate_model("Decision Tree", dt_model, X_test, y_test))
    results.append(evaluate_model("Naive Bayes",   nb_model, X_test, y_test))

    # === 6. Pilih dan simpan model terbaik ===
    best = max(results, key=lambda r: r["f1"])
    print(f"\n[INFO] Model terbaik berdasarkan F1-Score: {best['name']}")

    os.makedirs("./models", exist_ok=True)
    joblib.dump(best["model"], MODEL_OUTPUT)
    print(f"[INFO] Model disimpan ke: {MODEL_OUTPUT}")

    # Simpan juga info model mana yang dipilih (untuk referensi Node.js)
    with open("./models/model_info.txt", "w") as f:
        f.write(f"algorithm={best['name']}\n")
        f.write(f"accuracy={best['accuracy']:.4f}\n")
        f.write(f"f1={best['f1']:.4f}\n")
    print("[INFO] Info model disimpan ke: models/model_info.txt")
