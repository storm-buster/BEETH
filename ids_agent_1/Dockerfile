# Use the same Python base image for consistency
FROM python:3.9-slim

# Set the working directory
WORKDIR /app

# Install necessary libraries for the agent
# Add --default-timeout=100 to wait longer for downloads
RUN pip install --default-timeout=100 requests pandas

# Copy the application code and test data
COPY . .

# Command to run the agent
CMD ["python", "agent.py"]