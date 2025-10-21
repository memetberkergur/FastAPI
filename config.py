import os

class Settings:
    API_KEY = os.getenv("API_KEY", "change-me")
    EPICS_BACKEND = os.getenv("EPICS_BACKEND", "pyepics")  # "pyepics" | "caget"
    DEFAULT_TIMEOUT_MS = int(os.getenv("DEFAULT_TIMEOUT_MS", "1000"))
    # EPICS/CA ortam değişkenleri (gerekirse)
    EPICS_CA_ADDR_LIST = os.getenv("EPICS_CA_ADDR_LIST")  # örn: "10.0.0.255"
    EPICS_CA_AUTO_ADDR_LIST = os.getenv("EPICS_CA_AUTO_ADDR_LIST", "YES")

settings = Settings()
