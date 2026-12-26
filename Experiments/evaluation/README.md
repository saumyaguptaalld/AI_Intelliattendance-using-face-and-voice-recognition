# Independent Face Recognition Evaluation

## Objective

This directory contains an independent evaluation of the face-recognition pipeline used in the InteliAttendance application.

The experiment evaluates a dlib-based face recognition system using 128-dimensional face embeddings and a linear Support Vector Classifier (SVC).

The evaluation focuses on genuine-user recognition, false rejection rate (FRR), and false acceptance rate (FAR) for unknown-person images.

The production face-matching distance threshold is 0.60.
## Recognition Pipeline

The face-recognition pipeline consists of the following stages:

1. Face detection using dlib's frontal face detector.
2. Facial landmark detection using the 68-point shape predictor.
3. Feature extraction using dlib's face-recognition model.
4. Generation of 128-dimensional face embeddings.
5. Identity classification using a linear SVC with probability estimation and balanced class weights.
6. Euclidean-distance comparison against the stored reference embedding of the predicted identity.

A face is accepted when its Euclidean distance is less than or equal to the production threshold of 0.60.

The evaluation uses one stored reference embedding per enrolled identity to match the production matching approach.
## Dataset and Experimental Split

The experiments use the Labeled Faces in the Wild (LFW) dataset.

- 30 identities are selected based on the number of available images.
- 20 identities are assigned to the enrolled-user group.
- 10 identities are reserved as unknown-person subjects.
- Each enrolled identity has six enrollment candidates.
- Genuine-user images are divided into separate calibration and final-test sets.
- Unknown-person images are also divided into separate calibration and final-test sets.

The experiment contains:

| Data group | Images |
|---|---:|
| Enrollment candidates | 120 |
| Genuine calibration | 60 |
| Genuine final test | 60 |
| Unknown calibration | 50 |
| Unknown final test | 50 |

The split-generation script checks image-index overlap between enrollment, calibration, and test sets. It also checks overlap against the three earlier experiments.

**Important:** The images are separated, but the enrolled identities are shared across enrollment, calibration, and testing. Therefore, this experiment evaluates recognition of enrolled identities using separate images; it does not establish generalization to unseen identities.
## Calibration and Final-Test Results

Threshold calibration and final testing use separate image sets.

### Calibration

The calibration script evaluates thresholds from 0.30 to 0.70 using genuine and unknown calibration images.

At the production threshold of 0.60, calibration results were:

- Correct genuine recognition: 58/60
- False rejection rate: 3.33%
- Unknown-person false accepts: 17/50
- Overall false acceptance rate: 34%

### Independent Final Test

The final-test script evaluates the separately reserved genuine and unknown test images.

At the production threshold of 0.60:

| Metric | Result |
|---|---:|
| Correct genuine recognition | 58/60 |
| Genuine recognition rate | 96.67% |
| False rejection rate | 3.33% |
| Unknown-person false accepts | 19/50 |
| Overall false acceptance rate | 38% |
| Detected unknown embeddings | 48/50 |

The overall false acceptance rate uses all 50 unknown test images as its denominator. The two images without valid face embeddings are counted as non-acceptances.

The conditional false acceptance rate among the 48 detected unknown embeddings is 39.58%.

At threshold 0.55, the final test produced 56/60 correct genuine recognitions and 9/50 unknown-person false accepts.

These results illustrate the trade-off between genuine-user recognition and false acceptance. The threshold of 0.60 is the existing production setting, not a threshold claimed to be optimal.
## Reproducing the Experiment

Install the project dependencies from the repository root:

```bash
pip install -r requirements.txt
python Experiments/14_prepare_repeated_splits.py
python Experiments/repeated_splits/21_prepare_independent_validation.py
python Experiments/repeated_splits/22_extract_independent_embeddings.py
python Experiments/repeated_splits/28_train_single_reference_svc.py
python Experiments/repeated_splits/29_calibrate_single_reference.py
python Experiments/evaluation/30_evaluate_single_reference_final_test.py
```
## Generated Artifacts

The experiment generates intermediate data, trained models, and evaluation results.

Important output files include:

- `independent_validation_split.npz` — independent data split.
- `independent_validation_embeddings.npz` — extracted face embeddings.
- `independent_single_reference_model.joblib` — trained SVC model.
- `independent_single_reference_calibration.csv` — calibration results.
- `independent_single_reference_final_results.csv` — final-test results.

These generated artifacts are excluded from Git. Run the experiment scripts to recreate them.

## Limitations

- Evaluation uses LFW images, not a real-world attendance deployment dataset.
- Results apply to the selected enrolled identities and test images.
- Calibration and final testing use separate images, but share enrolled identities.
- The experiment does not establish performance on previously unseen identities.
- False acceptance remains substantial at the production threshold of 0.60.
- Results should not be interpreted as production-wide accuracy or a security guarantee.
