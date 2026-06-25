# Use a lightweight official Python image
FROM python:3.10-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    HUGGINGFACE_REPO="muraho-ai/tian-rw1-model"

# Set working directory inside container
WORKDIR /app

# Copy requirement files and install dependencies
# We can install the required Python packages directly
RUN pip install --no-cache-dir \
    fastapi \
    uvicorn \
    requests \
    huggingface_hub \
    pydantic \
    datasets \
    trl \
    peft \
    transformers \
    gtts

# Copy project files into container
COPY . /app

# Expose FastAPI backend port
EXPOSE 8000

# Command to start the backend gateway API
CMD ["python3", "tian_api_server.py"]
