# Daha kapsamlı, stabil Python imajı
FROM python:3.11-bookworm

# Çalışma dizini
WORKDIR /app

# Sistem bağımlılıklarını yükle (bilimsel modüller için)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    g++ \
    libffi-dev \
    libssl-dev \
    libxml2-dev \
    libxslt1-dev \
    && rm -rf /var/lib/apt/lists/*

# Gereksinimler
COPY requirements.txt .
RUN pip install --no-cache-dir --prefer-binary -r requirements.txt

# Kaynak kodu kopyala
COPY . .

# Port aç
EXPOSE 8000

# Uvicorn ile başlat
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
