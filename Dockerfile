# Dockerfile for Hermes Local AI Lab (Optional / Inference Runner)

FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Default environment variables for local inference
ENV LOCAL_LLM_BASE_URL=http://host.docker.internal:11434/v1
ENV LOCAL_LLM_MODEL=qwen2.5:1.5b

CMD ["python", "-m", "pytest", "-q"]
