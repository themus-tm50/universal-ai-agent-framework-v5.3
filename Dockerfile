# ============================================
# Universal Enterprise AI Architect - IGF v9.3
# Governance API Dockerfile
# ============================================

FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy governance kernel
COPY governance-kernel/ ./governance-kernel/

# Copy config
COPY config/ ./config/

# Copy API modules
COPY governance-kernel/api/ ./governance-kernel/api/
COPY governance-kernel/core/ ./governance-kernel/core/

# Set environment variables
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Expose port
EXPOSE 8000

# Run the API
CMD ["uvicorn", "governance-kernel.api.governance_os_api:router", "--host", "0.0.0.0", "--port", "8000"]
