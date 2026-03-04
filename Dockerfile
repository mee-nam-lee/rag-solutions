FROM python:3.11-slim

WORKDIR /app

# Install dependencies required for system-level execution if any (usually none for this app)
# COPY requirements.txt first to leverage Docker cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy all application code
COPY . .

# Cloud Run injects the PORT environment variable
ENV PORT=8080

# Command to run FastAPI server
CMD ["sh", "-c", "uvicorn backend.main:app --host 0.0.0.0 --port ${PORT}"]
