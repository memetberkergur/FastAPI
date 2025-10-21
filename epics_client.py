import json
import time
import subprocess
from typing import Any, Tuple, Optional

from config import settings

# PyEpics opsiyonel import
try:
    import epics  # type: ignore
    HAS_PYEPICS = True
except Exception:
    HAS_PYEPICS = False

class EPICSClient:
    def __init__(self, backend: str):
        self.backend = backend.lower()
        if self.backend == "pyepics" and not HAS_PYEPICS:
            raise RuntimeError("EPICS_BACKEND=pyepics seçildi ama 'pyepics' import edilemedi.")

    def get_pv(self, name: str, timeout_ms: int) -> Tuple[Any, Optional[float], str]:
        """
        PV değerini ve timestamp'ini döndürür.
        return: (value, ts_epoch, source)
        """
        timeout_s = max(0.001, timeout_ms / 1000.0)

        if self.backend == "pyepics":
            # PyEpics: doğrudan PV oku
            pv = epics.PV(name, auto_monitor=False, connection_timeout=timeout_s)
            if not pv.wait_for_connection(timeout_s):
                raise TimeoutError("PV bağlantısı başarısız.")
            # get() bazı kurulumlarda ts bilgisi vermeyebilir; PV objesinden de almayı dene
            value = pv.get(timeout=timeout_s)
            ts = None
            try:
                ts = pv.timestamp  # epoch seconds
            except Exception:
                pass
            return value, ts, "pyepics"

        elif self.backend == "caget":
            # caget -t: value only; -S: enum/string as string; -n: no newline? (tüm sistemlerde yok)
            # timestamp almak için caget -f veya -d? (dağıtıma göre değişebilir)
            # Burada sade: değeri al, ts olarak "şimdi" ver (epics tabanlı ts gerekirse formatı uyarlayabilirsin).
            cmd = ["caget", "-t", "-S", name]
            try:
                out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, timeout=timeout_s)
            except subprocess.TimeoutExpired:
                raise TimeoutError("caget timeout.")
            except subprocess.CalledProcessError as e:
                msg = e.output.decode(errors="ignore")
                if "not found" in msg.lower() or "can't find" in msg.lower():
                    raise FileNotFoundError(f"PV bulunamadı: {name}")
                raise RuntimeError(f"caget hata: {msg}")

            txt = out.decode().strip()
            value = _parse_caget_value(txt)
            ts = time.time()  # elimizde gerçek EPICS ts yoksa sistem zamanı
            return value, ts, "caget"

        else:
            raise ValueError(f"Bilinmeyen backend: {self.backend}")

def _parse_caget_value(raw: str) -> Any:
    # Basit dönüştürücü: sayıysa sayı, JSON gibiyse json, değilse string.
    raw_s = raw.strip()
    # JSON dizi/nesne gibi görünüyorsa
    if (raw_s.startswith("[") and raw_s.endswith("]")) or (raw_s.startswith("{") and raw_s.endswith("}")):
        try:
            return json.loads(raw_s)
        except Exception:
            return raw_s
    # Sayı mı?
    try:
        if "." in raw_s:
            return float(raw_s)
        return int(raw_s)
    except Exception:
        return raw_s
