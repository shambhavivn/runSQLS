# Use a Python 3.10 slim image
FROM python:3.10-slim-buster

# Set environment variables for non-root user creation (best practice)
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Set the working directory
WORKDIR /app

# Install dependencies (Copying requirements first utilizes Docker cache layers)
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . /app/

# Expose the port FastAPI runs on
EXPOSE 8000

# Command to run the application (0.0.0.0 makes it accessible outside the container)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]