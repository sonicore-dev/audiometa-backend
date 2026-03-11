from fastapi.responses import HTMLResponse
from dir_config import INDEX_FILE, UPDATE_CHECK_FILE
from config.server_config import app
from lib import updates_check_router

app.include_router(updates_check_router, prefix="/api")

@app.get("/", response_class=HTMLResponse)
async def home():
    if INDEX_FILE.exists():
        return INDEX_FILE.read_text(encoding="utf-8")
    return HTMLResponse(
        content="<h1>Index file not found.</h1>",
        status_code=500
    )

@app.get("/health")
async def health():
    return {"status": "online"}

@app.get("/version", response_class=HTMLResponse)
async def version_page():
    if UPDATE_CHECK_FILE.exists():
        return UPDATE_CHECK_FILE.read_text(encoding="utf-8")
    return HTMLResponse(
        content="<h1>Update page not found.</h1>",
        status_code=500
    )