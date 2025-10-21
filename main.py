from fastapi import FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional

from config import settings
from epics_client import EPICSClient

app = FastAPI(title="EPICS PV Adapter API", version="1.0.0")

# CORS gerekiyorsa düzenle
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # prod'da kısıtla
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)

# EPICS client init
try:
    client = EPICSClient(settings.EPICS_BACKEND)
except Exception as e:
    # Uygulama açılışında logla; ilk request'te de hata veririz
    import logging
    logging.exception("EPICS client init başarısız: %s", e)
    client = None

def _auth(api_key: Optional[str]):
    if not api_key or api_key != settings.API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")

@app.get("/pv")
def get_pv(
    name: str = Query(..., min_length=1, description="Okunacak PV adı"),
    timeout_ms: int = Query(settings.DEFAULT_TIMEOUT_MS, ge=1, le=30000),
    stringify: bool = Query(False, description="Dizileri/string olmayanları stringle dön")
    ,
    x_api_key: Optional[str] = Header(default=None, convert_underscores=False, alias="X-API-Key")
):
    _auth(x_api_key)

    if client is None:
        raise HTTPException(status_code=500, detail="EPICS client başlatılamadı (konfigürasyonu kontrol et).")

    try:
        value, ts, source = client.get_pv(name=name, timeout_ms=timeout_ms)
    except TimeoutError:
        raise HTTPException(status_code=408, detail=f"PV okuma timeout: {name}")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"PV bulunamadı: {name}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PV okuma hatası: {str(e)}")

    # İsteğe bağlı stringleştirme
    if stringify:
        value = str(value)

    return {
        "pv": name,
        "value": value,
        "ts": _to_iso8601(ts),
        "source": source
    }

def _to_iso8601(ts: Optional[float]) -> Optional[str]:
    if ts is None:
        return None
    import datetime as dt
    return dt.datetime.utcfromtimestamp(ts).replace(tzinfo=dt.timezone.utc).isoformat()
