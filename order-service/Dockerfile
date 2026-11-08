FROM python:3.11-alpine

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY app.py .

ENV PORT=5001
ENV CATALOG_URL=http://localhost:8080

EXPOSE 5001

CMD ["python", "app.py"]
