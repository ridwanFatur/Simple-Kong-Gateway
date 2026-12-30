import os

from fastapi import FastAPI

app = FastAPI()

SERVICE_NAME = os.getenv("SERVICE_NAME", "unknown")


@app.get("/")
async def root():
    return {
        "service": SERVICE_NAME,
        "message": f"Hello from {SERVICE_NAME}"
    }
