import json
import os
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import time
import requests
from requests.exceptions import ReadTimeout, ConnectionError as RequestsConnectionError


load_dotenv(override=True)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

default_allowed = [
	"http://localhost:8501",
	"http://127.0.0.1:8501",
]

origins_env = os.getenv("ALLOWED_ORIGINS", ",".join(default_allowed))
ALLOWED_ORIGINS: List[str] = [o.strip() for o in origins_env.split(",") if o.strip()]

app = FastAPI()

app.add_middleware(
	CORSMiddleware,
	allow_origins=ALLOWED_ORIGINS,
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"]
)


@app.get("/mint-ephemeral")
def mint_ephemeral():
    """Mint an ephemeral WebRTC token (minimal GA payload)."""
    if not OPENAI_API_KEY:
        raise HTTPException(status_code=500, detail="OPENAI_API_KEY not set on server")

    url = "https://api.openai.com/v1/realtime/sessions"
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "gpt-realtime",
        "voice": "verse",
        "modalities": ["audio", "text"]
    }

    try:
        # Configurable timeouts via environment
        connect_timeout = float(os.getenv("OPENAI_CONNECT_TIMEOUT", "10"))
        read_timeout = float(os.getenv("OPENAI_READ_TIMEOUT", "60"))
        max_attempts = int(os.getenv("OPENAI_RETRY_ATTEMPTS", "3"))
        base_backoff = float(os.getenv("OPENAI_RETRY_BACKOFF", "0.7"))

        session = requests.Session()

        last_error: str = ""
        for attempt in range(1, max_attempts + 1):
            try:
                r = session.post(url, headers=headers, json=payload, timeout=(connect_timeout, read_timeout))
                if r.status_code >= 400:
                    # Do not retry on 4xx (client issues); return immediately
                    raise HTTPException(status_code=r.status_code, detail=r.text)
                return r.json()
            except (ReadTimeout, RequestsConnectionError) as e:
                last_error = f"{type(e).__name__}: {e}"
                if attempt < max_attempts:
                    time.sleep(base_backoff * attempt)
                    continue
                raise HTTPException(status_code=500, detail=last_error)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


