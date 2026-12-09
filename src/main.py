from fastapi import FastAPI

from src.api.routes import router


app = FastAPI(
    title="Scientific Document Intelligence",
    description="AI-powered scientific document processing",
    version="0.1.0"
)

app.include_router(router)