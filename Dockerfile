# 1. Pull the official base operating system and runtime engine
FROM python:3.11-slim

# 2. Establish the default working directory inside the isolated container
WORKDIR /app

# 3. Install operating-system level binary utilities
RUN apt-get update && apt-get install -y \
    ffmpeg \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 4. Copy the python package manifest first to leverage caching layers
COPY requirements.txt .

# 5. Execute compilation of Python libraries directly inside the container filesystem
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copy the entire local project directory into the container
COPY . .

# 7. Document the network port restriction mapping
EXPOSE 8501

# 8. Set the permanent startup execution command sequence
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]