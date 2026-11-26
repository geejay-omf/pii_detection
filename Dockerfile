# Use Python 3.11 slim image for smaller size
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Download spacy language model
RUN python -m pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_lg-3.7.1/en_core_web_lg-3.7.1-py3-none-any.whl

# Copy source code
COPY src/ ./src/

# Set environment variables with defaults
ENV INPUT_FILE=/data/input.csv
ENV OUTPUT_FILE=/data/output.log
ENV MIN_CONFIDENCE=0.5
ENV LANGUAGE=en

# Run the detector script
CMD ["python", "src/detector.py"]
