
from pathlib import Path
import numpy as np
import dlib
import face_recognition_models
from sklearn.datasets import fetch_lfw_people

# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

SPLIT_PATH = BASE_DIR / "independent_validation_split.npz"
OUTPUT_PATH = BASE_DIR / "independent_validation_embeddings.npz"

# --------------------------------------------------
# LOAD LFW DATASET
# --------------------------------------------------

print("Loading LFW dataset...")

lfw = fetch_lfw_people(
    min_faces_per_person=10,
    color=True,
    resize=1.0
)

images = np.clip(
    lfw.images * 255,
    0,
    255
).astype(np.uint8)

print("Dataset shape:", images.shape)

# --------------------------------------------------
# INITIALIZE DLIB MODELS
# --------------------------------------------------

print("\nInitializing dlib models...")

detector = dlib.get_frontal_face_detector()

sp = dlib.shape_predictor(
    face_recognition_models.pose_predictor_model_location()
)

facerec = dlib.face_recognition_model_v1(
    face_recognition_models.face_recognition_model_location()
)

# --------------------------------------------------
# EMBEDDING EXTRACTION
# --------------------------------------------------

def extract_embedding(image):

    faces = detector(image, 1)

    # Require exactly one detected face
    if len(faces) != 1:
        return None

    shape = sp(image, faces[0])

    descriptor = facerec.compute_face_descriptor(
        image,
        shape,
        1
    )

    return np.asarray(
        descriptor,
        dtype=np.float64
    )


def process_images(indices, dataset_name):

    embeddings = []

    successful = 0

    print(f"\nProcessing {dataset_name}...")

    for i, idx in enumerate(indices):

        embedding = extract_embedding(images[idx])

        if embedding is None:
            embeddings.append(
                np.full(128, np.nan, dtype=np.float64)
            )
        else:
            embeddings.append(embedding)
            successful += 1

        if (i + 1) % 20 == 0 or i + 1 == len(indices):
            print(
                f"{dataset_name}: "
                f"{i + 1}/{len(indices)} processed"
            )

    embeddings = np.asarray(
        embeddings,
        dtype=np.float64
    )

    print(
        f"{dataset_name}: "
        f"{successful}/{len(indices)} valid embeddings "
        f"({successful / len(indices) * 100:.2f}%)"
    )

    return embeddings


# --------------------------------------------------
# LOAD INDEPENDENT SPLIT
# --------------------------------------------------

print("\nLoading independent split...")

split = np.load(
    SPLIT_PATH,
    allow_pickle=True
)

# --------------------------------------------------
# EXTRACT ALL FIVE DATASETS
# --------------------------------------------------

enrollment_embeddings = process_images(
    split["enrollment_indices"],
    "Enrollment"
)

genuine_cal_embeddings = process_images(
    split["genuine_cal_indices"],
    "Genuine calibration"
)

genuine_test_embeddings = process_images(
    split["genuine_test_indices"],
    "Genuine test"
)

unknown_cal_embeddings = process_images(
    split["unknown_cal_indices"],
    "Unknown calibration"
)

unknown_test_embeddings = process_images(
    split["unknown_test_indices"],
    "Unknown test"
)

# --------------------------------------------------
# SAVE EMBEDDINGS AND LABELS
# --------------------------------------------------

np.savez_compressed(
    OUTPUT_PATH,

    enrollment_embeddings=enrollment_embeddings,
    enrollment_labels=split["enrollment_labels"],

    genuine_cal_embeddings=genuine_cal_embeddings,
    genuine_cal_labels=split["genuine_cal_labels"],

    genuine_test_embeddings=genuine_test_embeddings,
    genuine_test_labels=split["genuine_test_labels"],

    unknown_cal_embeddings=unknown_cal_embeddings,
    unknown_cal_labels=split["unknown_cal_labels"],

    unknown_test_embeddings=unknown_test_embeddings,
    unknown_test_labels=split["unknown_test_labels"]
)

split.close()

# --------------------------------------------------
# FINAL AUDIT
# --------------------------------------------------

print("\n" + "=" * 65)
print("INDEPENDENT EMBEDDING EXTRACTION SUMMARY")
print("=" * 65)

print("Enrollment:", enrollment_embeddings.shape)
print("Genuine calibration:", genuine_cal_embeddings.shape)
print("Genuine test:", genuine_test_embeddings.shape)
print("Unknown calibration:", unknown_cal_embeddings.shape)
print("Unknown test:", unknown_test_embeddings.shape)

print("\nAll embedding dimensions:", enrollment_embeddings.shape[1])

print("\nSaved:", OUTPUT_PATH)
print("EXTRACTION COMPLETED")
