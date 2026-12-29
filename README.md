# InteliAIattendance-using-face-and-voice-recognition
InteliAIattendance is an AI-powered attendance management application built with Streamlit. It provides dedicated teacher and student portals, using face recognition on classroom photos and voice recognition on audio recordings to automate attendance tracking. The application uses facial and voice embeddings for biometric identification, with a Linear SVC classifier for face recognition and cosine similarity for voice recognition. The face recognition pipeline was independently evaluated using the Labeled Faces in the Wild (LFW) dataset, achieving **88.3% genuine-user recognition** and a **0% false acceptance rate for unknown individuals** at the existing production distance threshold of 0.50. Supabase (PostgreSQL) manages student and teacher records, subjects, enrollments, and attendance data.

Containerized the Flask backend and Streamlit frontend as separate Docker services; optimized the Streamlit image using CPU-only PyTorch and dependency optimization, reducing image size from 10.5 GB to 4.12 GB (60.8%).

# Technologies Used
- **Programming:** Python
- **Frontend & Application Development:** Streamlit, Flask
- **Face Recognition:** dlib, 128-dimensional facial embeddings, scikit-learn, Linear SVC, threshold-based recognition evaluation
- **Voice Recognition:** Resemblyzer, librosa, 256-dimensional voice embeddings, cosine similarity
- **Database:** Supabase (PostgreSQL)
- **Security:** bcrypt password hashing
- **QR Code Generation:** Segno
- **Deployment**: Docker, multi-container architecture, CPU-only PyTorch and image-size optimization.

# Live Applications
# Landing Page (Vercel): [https://intelli-ai-attendance-landing-page.vercel.app/](https://intelli-ai-attendance-landing-page.vercel.app/)
# Attendance Application (Streamlit): [https://ai-inteli-attendance-main.streamlit.app/](https://ai-inteli-attendance-main.streamlit.app/)
## Screenshots

### Landing Page

![AI Attendance landing page](images/landing-page.png)

### Attendance App

![AI Attendance app](images/attendance-app.png)

## Architecture
The application consists of two separate services:
•	Flask: Landing page and application navigation.
•	Streamlit: Teacher and student portals, biometric identification, and attendance management.
•	Supabase: Cloud-hosted PostgreSQL database accessed by the Streamlit application.
## Face Recognition Evaluation

The face-recognition pipeline was independently evaluated using the Labeled Faces in the Wild (LFW) dataset.

**Final-test results at the existing production distance threshold of 0.50:**

| Metric | Result |
|---|---:|
| Genuine-user recognition | 53/60 (88.3%) |
| False rejection rate | 11.67% |
| Unknown-person false acceptance rate | 0/50 (0%) |

**Final-test results at the distance threshold of 0.60:**

| Metric | Result |
|---|---:|
| Genuine-user recognition | 58/60 (96.7%) |
| False rejection rate | 3.33% |
| Unknown-person false acceptance rate | 19/50 (38%) |

### Recognition Performance

![Genuine Recognition Rate vs. Distance Threshold](Experiments/repeated_splits/genuine_recognition_vs_threshold.png)

### False Acceptance Rate

![False Acceptance Rate vs. Distance Threshold](Experiments/repeated_splits/false_acceptance_rate_vs_threshold.png)

The evaluation uses one reference embedding per enrolled identity and a linear SVC classifier. It uses separate calibration and final-test images, but does not evaluate generalization to unseen identities.

For the experimental methodology, reproducibility instructions, detailed results, and limitations, see:

[Independent Face Recognition Evaluation](Experiments/evaluation/README.md)
# Docker Deployment
The Flask and Streamlit applications are containerized separately using Docker and managed together using Docker Compose.
# Docker Hub Images
Both application images are maintained under a single Docker Hub repository with separate tags.
# Docker Hub Repository:
https://hub.docker.com/r/kritika000/intelligent_ai_attendance_system
# Service	Image Tag
Flask frontend	flask
Streamlit application	streamlit
# Run Locally Using Docker Compose
Clone the repository:
git clone https://github.com/saumyaguptaalld/AI_Intelliattendance-using-face-and-voice-recognition.git
cd AI_Intelliattendance-using-face-and-voice-recognition
Configure the required environment variables and credentials.
Build and start both services:
docker compose up --build -d
# Access the applications:
•	Flask landing page: http://localhost:5002
•	Streamlit attendance application: http://localhost:8501
Stop the services:
docker compose down
@'
