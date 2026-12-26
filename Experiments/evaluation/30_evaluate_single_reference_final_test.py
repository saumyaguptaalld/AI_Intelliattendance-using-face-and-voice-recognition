
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

EVALUATION_DIR = Path(__file__).resolve().parent
EXPERIMENT_DIR = EVALUATION_DIR.parent / "repeated_splits"

MODEL_PATH = EXPERIMENT_DIR / "independent_single_reference_model.joblib"
EMBEDDINGS_PATH = EXPERIMENT_DIR / "independent_validation_embeddings.npz"

CSV_PATH = EVALUATION_DIR / "independent_single_reference_final_results.csv"

artifact = joblib.load(MODEL_PATH)
data = np.load(EMBEDDINGS_PATH)

model = artifact["model"]
references = artifact["reference_embeddings"]
reference_labels = artifact["reference_labels"]

genuine_X = data["genuine_test_embeddings"]
genuine_y = data["genuine_test_labels"]
unknown_X = data["unknown_test_embeddings"]

THRESHOLDS = [0.55, 0.60]


def evaluate(embedding):

    predicted_id = model.predict(embedding.reshape(1, -1))[0]

    index = np.where(reference_labels == predicted_id)[0][0]

    distance = np.linalg.norm(
        references[index] - embedding
    )

    return predicted_id, distance


genuine_results = []

for embedding, true_id in zip(genuine_X, genuine_y):

    if not np.all(np.isfinite(embedding)):
        genuine_results.append((False, False, np.nan))
        continue

    predicted_id, distance = evaluate(embedding)

    genuine_results.append((
        True,
        predicted_id == true_id,
        distance
    ))


unknown_results = []

for embedding in unknown_X:

    if not np.all(np.isfinite(embedding)):
        unknown_results.append((False, np.nan))
        continue

    _, distance = evaluate(embedding)
    unknown_results.append((True, distance))


genuine_total = len(genuine_results)
unknown_total = len(unknown_results)

genuine_detected = sum(r[0] for r in genuine_results)
unknown_detected = sum(r[0] for r in unknown_results)

rows = []

for threshold in THRESHOLDS:

    correct_genuine = sum(
        valid and correct and distance <= threshold
        for valid, correct, distance in genuine_results
    )

    wrong_id_accepted = sum(
        valid and not correct and distance <= threshold
        for valid, correct, distance in genuine_results
    )

    false_accepts = sum(
        valid and distance <= threshold
        for valid, distance in unknown_results
    )

    rows.append({
        "threshold": threshold,
        "correct_genuine": correct_genuine,
        "genuine_total": genuine_total,
        "FRR_percent": round(
            (genuine_total - correct_genuine)
            / genuine_total * 100, 2
        ),
        "wrong_ID_accepted": wrong_id_accepted,
        "false_accepts": false_accepts,
        "unknown_total": unknown_total,
        "FAR_overall_percent": round(
            false_accepts / unknown_total * 100, 2
        ),
        "FAR_conditional_percent": round(
            false_accepts / unknown_detected * 100, 2
        ) if unknown_detected else 0
    })


df = pd.DataFrame(rows)

print("=" * 95)
print("PRODUCTION-MATCHED SINGLE-REFERENCE FINAL TEST")
print("=" * 95)

print(f"Genuine detection: {genuine_detected}/{genuine_total}")
print(f"Unknown detection: {unknown_detected}/{unknown_total}")

print("\n" + df.to_string(index=False))

df.to_csv(CSV_PATH, index=False)

print("\nSaved:", CSV_PATH)
print("\nFinal test was not used for threshold selection.")
