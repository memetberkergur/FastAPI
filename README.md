# ⚡ EPICS PV Adapter API

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.12.3-blue?logo=python)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)

> Minimal EPICS PV reader API built with **FastAPI** and **Docker Compose**  
> It securely reads PV values using `pyepics` or `caget` and exposes them via REST.

---

## 🚀 Features

- 🔐 **API Key** authentication (`X-API-Key` header)  
- ⚙️ **EPICS backend**: choose `pyepics` or `caget`  
- 🌐 **REST endpoint** → `/pv?name=MY:PV:NAME`  
- 📄 Auto docs via **Swagger UI** at `/docs`  
- 🐳 Fully containerized with **Docker Compose**

---

## 📂 Project Structure

epics-api/
├── main.py # FastAPI app entrypoint
├── epics_client.py # Handles PV reading via pyepics or caget
├── config.py # Environment & settings
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env # API_KEY & EPICS configs
└── README.md


---

## ⚙️ Setup

### 1️⃣ Create `.env`
```bash
API_KEY=your-api-key
EPICS_BACKEND=pyepics
DEFAULT_TIMEOUT_MS=1000

# Optional:
# EPICS_CA_ADDR_LIST=10.0.0.255
# EPICS_CA_AUTO_ADDR_LIST=YES
```


### 2️⃣ Build & Run
```bash
docker compose up -d --build
```

### 🧪 Usage

```bash
curl -s "http://localhost:8000/pv?name=A.B.C.D" \
  -H "X-API-Key: your-api-key"
```  
### Example Response
```json
{
  "pv": "A.B.C.D",
  "value": 12.34,
  "ts": "2025-10-21T13:55:12Z",
  "source": "pyepics"
}
```


### 🐍 Development (without Docker)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```