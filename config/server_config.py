import socket
from fastapi import FastAPI
from pathlib import Path

from config.app_id_config import APP_NAME, APP_VERSION, DESCRIPTION

DEV_ENV = False

LOCAL_PROTOCOL = "http"
LOCAL_IP = socket.gethostbyname(socket.gethostname())
LOCAL_PORT = 8000

FINAL_IP = f"{LOCAL_PROTOCOL}://{LOCAL_IP}:{LOCAL_PORT}"

PROD_PROTOCOL = "https"
PROD_SUBDOMAIN = "audiometa-5ap9"
PROD_DOMAIN = "onrender.com"

PROD_URL = f"{PROD_PROTOCOL}://{PROD_SUBDOMAIN}.{PROD_DOMAIN}"

SERVER_URL = FINAL_IP if DEV_ENV else PROD_URL
print(f"Server URL: {SERVER_URL}")

app = FastAPI(
    title=APP_NAME,
    description=DESCRIPTION,
    version=APP_VERSION
)

SERVER_HOST = "0.0.0.0"
SERVER_PORT = 8000
