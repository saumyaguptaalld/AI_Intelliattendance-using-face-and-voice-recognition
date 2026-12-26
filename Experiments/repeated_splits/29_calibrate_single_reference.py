
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent

artifact = joblib.load(
    BASE_DIR / "independent_single_reference_model.joblib"
)

data = np.load(
    BASE_DIR / "independent_validation_embeddings.npz"
)

model = artifact["model"]
references = artifact["reference_embeddings"]
reference_labels = artifact["reference_labels"]

genuine_X = data["genuine_cal_embeddings"]
genuine_y = data["genuine_cal_labels"]
unknown_X = data["unknown_cal_embeddings"]


def evaluate(embedding):
    predicted_id = model.predict(embedding.reshape(1, -1))[0]

    # Exactly one reference per predicted identity.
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


thresholds = [
    0.30, 0.35, 0.40, 0.45, 0.50,
    0.55, 0.60, 0.65, 0.70
]

rows = []

for threshold in thresholds:

    genuine_accepted = sum(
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
        "correct_genuine": genuine_accepted,
        "genuine_total": len(genuine_results),
        "FRR_percent": round(
            (len(genuine_results) - genuine_accepted)
            / len(genuine_results) * 100, 2
        ),
        "wrong_ID_accepted": wrong_id_accepted,
        "false_accepts": false_accepts,
        "unknown_total": len(unknown_results),
        "FAR_overall_percent": round(
            false_accepts / len(unknown_results) * 100, 2
        )
    })


df = pd.DataFrame(rows)

print("=" * 90)
print("PRODUCTION-MATCHED SINGLE-REFERENCE CALIBRATION")
print("=" * 90)

print(df.to_string(index=False))

output = BASE_DIR / "independent_single_reference_calibration.csv"
df.to_csv(output, index=False)

print("\nSaved:", output)

print("\nCURRENT PRODUCTION THRESHOLD — 0.60")
print(df[df["threshold"] == 0.60].to_string(index=False))
