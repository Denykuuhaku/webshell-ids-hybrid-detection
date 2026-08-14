"""
predict.py
Script Python yang dipanggil Node.js via child_process.
Menerima 3 fitur sebagai argumen, mengembalikan prediksi sebagai JSON.
"""

import sys
import json
import joblib
import os
import pandas as pd
import warnings
warnings.filterwarnings("ignore")  # suppress sklearn warnings

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")

# Nama kolom harus persis sama dengan saat training
FEATURE_NAMES = ["dangerous_function_count", "file_length", "entropy"]

def predict(dangerous_count, file_length, entropy):
    if not os.path.exists(MODEL_PATH):
        return {
            "success": False,
            "error": f"Model tidak ditemukan: {MODEL_PATH}"
        }

    model = joblib.load(MODEL_PATH)

    # Pakai DataFrame dengan nama kolom — sama persis seperti saat training
    features_df = pd.DataFrame(
        [[dangerous_count, file_length, entropy]],
        columns=FEATURE_NAMES
    )

    prediction   = int(model.predict(features_df)[0])
    probabilities = model.predict_proba(features_df)[0]

    label         = "WEBSHELL" if prediction == 1 else "AMAN"
    prob_webshell = round(float(probabilities[1]), 4)
    prob_benign   = round(float(probabilities[0]), 4)

    return {
        "success": True,
        "prediction": prediction,
        "label": label,
        "probability": {
            "webshell": prob_webshell,
            "benign": prob_benign
        },
        "features_used": {
            "dangerous_function_count": dangerous_count,
            "file_length": file_length,
            "entropy": entropy
        }
    }

if __name__ == "__main__":
    if len(sys.argv) != 4:
        result = {
            "success": False,
            "error": "Butuh tepat 3 argumen: dangerous_count file_length entropy"
        }
    else:
        try:
            dangerous_count = int(sys.argv[1])
            file_length     = int(sys.argv[2])
            entropy         = float(sys.argv[3])
            result          = predict(dangerous_count, file_length, entropy)
        except ValueError as e:
            result = {
                "success": False,
                "error": f"Argumen tidak valid: {str(e)}"
            }

    print(json.dumps(result))
