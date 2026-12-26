
from pathlib import Path
from collections import Counter
import numpy as np
from sklearn.datasets import fetch_lfw_people

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

SEEDS = [42, 123, 2026]
NEW_SEED = 20261225

ENROLLMENT_CANDIDATES_PER_ID = 6
GENUINE_CALIBRATION_PER_ID = 3
GENUINE_TEST_PER_ID = 3

UNKNOWN_CALIBRATION_PER_ID = 5
UNKNOWN_TEST_PER_ID = 5

# --------------------------------------------------
# LOAD DATASET
# --------------------------------------------------

print("Loading LFW dataset...")

lfw = fetch_lfw_people(
    min_faces_per_person=10,
    color=True,
    resize=1.0
)

labels = lfw.target

image_counts = Counter(labels)

selected_ids = [
    identity
    for identity, count in image_counts.most_common(30)
]

enrolled_ids = selected_ids[:20]
unknown_ids = selected_ids[20:30]

# --------------------------------------------------
# COLLECT PREVIOUSLY USED INDICES
# --------------------------------------------------

used_indices = set()

for seed in SEEDS:

    path = BASE_DIR / f"split_{seed}.npz"

    if not path.exists():
        raise FileNotFoundError(path)

    data = np.load(path)

    for key in [
        "enrollment_indices",
        "genuine_indices",
        "unknown_indices"
    ]:
        used_indices.update(data[key].tolist())

    data.close()

print("Previously used unique images:", len(used_indices))

# --------------------------------------------------
# CREATE NEW DISJOINT SPLIT
# --------------------------------------------------

rng = np.random.default_rng(NEW_SEED)

enrollment_indices = []
enrollment_labels = []

genuine_cal_indices = []
genuine_cal_labels = []

genuine_test_indices = []
genuine_test_labels = []

unknown_cal_indices = []
unknown_cal_labels = []

unknown_test_indices = []
unknown_test_labels = []

# Enrolled identities
for identity in enrolled_ids:

    available = np.array([
        idx for idx in np.where(labels == identity)[0]
        if idx not in used_indices
    ])

    required = (
        ENROLLMENT_CANDIDATES_PER_ID
        + GENUINE_CALIBRATION_PER_ID
        + GENUINE_TEST_PER_ID
    )

    if len(available) < required:
        raise ValueError(
            f"Insufficient images for enrolled ID {identity}: "
            f"{len(available)} available, {required} required."
        )

    selected = rng.permutation(available)[:required]

    enrollment = selected[:6]
    genuine_cal = selected[6:9]
    genuine_test = selected[9:12]

    enrollment_indices.extend(enrollment)
    enrollment_labels.extend([identity] * len(enrollment))

    genuine_cal_indices.extend(genuine_cal)
    genuine_cal_labels.extend([identity] * len(genuine_cal))

    genuine_test_indices.extend(genuine_test)
    genuine_test_labels.extend([identity] * len(genuine_test))


# Unknown identities
for identity in unknown_ids:

    available = np.array([
        idx for idx in np.where(labels == identity)[0]
        if idx not in used_indices
    ])

    required = (
        UNKNOWN_CALIBRATION_PER_ID
        + UNKNOWN_TEST_PER_ID
    )

    if len(available) < required:
        raise ValueError(
            f"Insufficient images for unknown ID {identity}: "
            f"{len(available)} available, {required} required."
        )

    selected = rng.permutation(available)[:required]

    unknown_cal = selected[:5]
    unknown_test = selected[5:10]

    unknown_cal_indices.extend(unknown_cal)
    unknown_cal_labels.extend([identity] * len(unknown_cal))

    unknown_test_indices.extend(unknown_test)
    unknown_test_labels.extend([identity] * len(unknown_test))


# --------------------------------------------------
# CONVERT TO ARRAYS
# --------------------------------------------------

split = {
    "enrollment_indices": np.array(enrollment_indices),
    "enrollment_labels": np.array(enrollment_labels),

    "genuine_cal_indices": np.array(genuine_cal_indices),
    "genuine_cal_labels": np.array(genuine_cal_labels),

    "genuine_test_indices": np.array(genuine_test_indices),
    "genuine_test_labels": np.array(genuine_test_labels),

    "unknown_cal_indices": np.array(unknown_cal_indices),
    "unknown_cal_labels": np.array(unknown_cal_labels),

    "unknown_test_indices": np.array(unknown_test_indices),
    "unknown_test_labels": np.array(unknown_test_labels),
}

# --------------------------------------------------
# VERIFY NO OVERLAP
# --------------------------------------------------

all_new_indices = []

for key in [
    "enrollment_indices",
    "genuine_cal_indices",
    "genuine_test_indices",
    "unknown_cal_indices",
    "unknown_test_indices"
]:
    all_new_indices.extend(split[key].tolist())

assert len(all_new_indices) == len(set(all_new_indices)), \
    "Overlap detected between new datasets!"

assert not (set(all_new_indices) & used_indices), \
    "New dataset overlaps with previous experiments!"

# --------------------------------------------------
# SAVE
# --------------------------------------------------

output_path = BASE_DIR / "independent_validation_split.npz"

np.savez_compressed(output_path, **split)

print("\n" + "=" * 65)
print("INDEPENDENT VALIDATION SPLIT")
print("=" * 65)

for key, value in split.items():
    print(f"{key}: {value.shape}")

print("\nTotal new images:", len(all_new_indices))
print("Previously used overlap: 0")
print("Internal overlap: 0")

print("\nDATA SEPARATION: PASSED")
print("Saved:", output_path)
