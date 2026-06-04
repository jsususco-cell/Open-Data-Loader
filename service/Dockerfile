# OpenDataLoader PDF service: Python API + a JRE (the engine ships as a Java JAR
# inside the opendataloader-pdf pip package, invoked via `java -jar`).
FROM python:3.11-slim

# OpenDataLoader requires Java 11+. default-jre-headless on Debian bookworm = OpenJDK 17.
RUN apt-get update \
    && apt-get install -y --no-install-recommends default-jre-headless \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 5050

# Verify Java + the bundled JAR resolve at build time (fails fast if missing).
RUN java -version

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "5050"]
