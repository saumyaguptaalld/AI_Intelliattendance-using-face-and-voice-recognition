
import os
import numpy as np
from collections import Counter
from sklearn.datasets import fetch_lfw_people

# --------------------------------------------------
# 1. Load LFW
# --------------------------------------------------

lfw = fetch_lfw_people(
    min_faces_per_person=10,
    color=True,
    resize=1.0
)

labels = lfw.target
names = lfw.target_names

# Keep the same 30 identities as the original experiment
image_counts = Counter(labels)

selected_ids = [
    identity
    for identity, count in image_counts.most_common(30)
]

enrolled_ids = selected_ids[:20]
unknown_ids = selected_ids[20:30]

seeds = [42, 123, 2026]

os.makedirs("Experiments/repeated_splits", exist_ok=True)

# --------------------------------------------------
# 2. Prepare each split
# --------------------------------------------------

for seed in seeds:

    rng = np.random.default_rng(seed)

    enrollment_indices = []
    enrollment_labels = []

    genuine_indices = []
    genuine_labels = []

    unknown_indices = []
    unknown_labels = []

    # Enrollment and genuine test images
    for identity in enrolled_ids:

        indices = np.where(labels == identity)[0]
        indices = rng.permutation(indices)

        # Three enrollment candidates
        selected_enrollment = indices[:6]

        # Three separate genuine test images
        selected_genuine = indices[6:9]

        enrollment_indices.extend(selected_enrollment)
        enrollment_labels.extend([identity] * 6)

        genuine_indices.extend(selected_genuine)
        genuine_labels.extend([identity] * 3)

    # Unknown identities
    # Select 7 enrollment candidates and 3 genuine test images changes made after exp 16, before that the numbers were 5
    for identity in unknown_ids:

        indices = np.where(labels == identity)[0]
        indices = rng.permutation(indices)

        selected_unknown = indices[:5]

        unknown_indices.extend(selected_unknown)
        unknown_labels.extend([identity] * 5)

    # Convert to arrays
    enrollment_indices = np.asarray(enrollment_indices)
    enrollment_labels = np.asarray(enrollment_labels)

    genuine_indices = np.asarray(genuine_indices)
    genuine_labels = np.asarray(genuine_labels)

    unknown_indices = np.asarray(unknown_indices)
    unknown_labels = np.asarray(unknown_labels)

    # --------------------------------------------------
    # 3. Verify separation
    # --------------------------------------------------

    assert len(set(enrollment_indices) & set(genuine_indices)) == 0

    assert len(set(enrollment_indices) & set(unknown_indices)) == 0

    assert len(set(genuine_indices) & set(unknown_indices)) == 0

    assert len(enrollment_indices) == 120
    assert len(genuine_indices) == 60
    assert len(unknown_indices) == 50

    # Save split
    output_path = (
        f"Experiments/repeated_splits/split_{seed}.npz"
    )

    np.savez_compressed(
        output_path,
        enrollment_indices=enrollment_indices,
        enrollment_labels=enrollment_labels,
        genuine_indices=genuine_indices,
        genuine_labels=genuine_labels,
        unknown_indices=unknown_indices,
        unknown_labels=unknown_labels
    )

    print("\n" + "=" * 60)
    print(f"SPLIT SEED: {seed}")
    print("=" * 60)

    print("Enrolled identities:", len(enrolled_ids))
    print("Unknown identities:", len(unknown_ids))
    print("Enrollment candidates:", len(enrollment_indices))
    print("Genuine test images:", len(genuine_indices))
    print("Unknown test images:", len(unknown_indices))
    print("Enrollment/test overlap: None")
    print("Saved:", output_path)

print("\nAll repeated splits prepared successfully.")
