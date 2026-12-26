
from pathlib import Path
from collections import Counter

import numpy as np
import joblib
from sklearn.svm import SVC

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "independent_validation_embeddings.npz"
OUTPUT_PATH = BASE_DIR / "independent_single_reference_model.joblib"

data = np.load(DATA_PATH)

X_all = data["enrollment_embeddings"]
y_all = data["enrollment_labels"]

selected_X = []
selected_y = []

print("=" * 65)
print("PRODUCTION-MATCHED SINGLE-REFERENCE SVC TRAINING")
print("=" * 65)

for identity in sorted(np.unique(y_all)):

    indices = np.where(y_all == identity)[0]

    valid_indices = [
        idx for idx in indices
        if np.all(np.isfinite(X_all[idx]))
    ]

    if not valid_indices:
        raise ValueError(
            f"No valid enrollment embedding for identity {identity}"
        )

    # Select first valid candidate to maintain enrollment order.
    chosen = valid_indices[0]

    selected_X.append(X_all[chosen])
    selected_y.append(identity)

    print(
        f"Identity {identity:3d}: "
        f"selected candidate {chosen}"
    )

X_train = np.asarray(selected_X, dtype=np.float64)
y_train = np.asarray(selected_y)

counts = Counter(y_train)

assert len(counts) == 20
assert all(count == 1 for count in counts.values())
assert X_train.shape == (20, 128)
assert np.all(np.isfinite(X_train))

print("\nTRAINING AUDIT")
print("-" * 65)
print("Training embeddings:", len(X_train))
print("Identity classes:", len(counts))
print("References per identity: 1")
print("Embedding dimensions:", X_train.shape[1])

# Match production SVC configuration.
model = SVC(
    kernel="linear",
    probability=True,
    class_weight="balanced"
)

model.fit(X_train, y_train)

artifact = {
    "model": model,
    "reference_embeddings": X_train,
    "reference_labels": y_train,
    "reference_count_per_identity": 1,
    "identity_labels": sorted(counts.keys())
}

joblib.dump(artifact, OUTPUT_PATH)

print("\n" + "=" * 65)
print("SINGLE-REFERENCE TRAINING COMPLETE")
print("=" * 65)
print("Model saved:", OUTPUT_PATH)
print("SVC classes:", len(model.classes_))
