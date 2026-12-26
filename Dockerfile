FROM python:3.12-slim

WORKDIR /app
# Install required Linux packages
# build-essential and cmake: compilation tools
# libgl1 and libglib2.0-0: graphics-related runtime libraries.
# libportaudio2: audio-related runtime library
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    git \
    libgl1 \
    libglib2.0-0 \
    libportaudio2 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]
