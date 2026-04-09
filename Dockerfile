# Use moderate Python version
FROM python:3.10-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    STREAMLIT_SERVER_PORT=8501 \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0

# Expose Streamlit port
EXPOSE 8501

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy ALL files first so setup.py is present for '-e .' in requirements.txt
COPY . .

# Upgrade pip and install requirements
RUN pip3 install --upgrade pip
RUN pip3 install -r requirements.txt

# Install the local package in editable mode (redundant if in requirements but safe)
RUN pip3 install -e .

# Command to run the application
ENTRYPOINT ["streamlit", "run", "app.py"]
