from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager
import uvicorn

from config import app_settings
from routes import service, health



app = FastAPI(
    title=app_settings.APP_NAME,
    description=app_settings.APP_DESCRIPTION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=HTMLResponse, tags=["Root"])
async def root():
    return """
    <h2 style="text-align:center">
        Click
        <a href="/docs">API DOCs</a>
        to see the API docs
    </h2>
    """

app.include_router(service, prefix=app_settings.ROOT)
app.include_router(health)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=app_settings.DOMAIN,
        port=app_settings.PORT,
        reload=app_settings.DEBUG_MODE,
        workers=1,  # Use 1 worker for development, override with gunicorn for production
        log_level="info",
        access_log=True
    )
