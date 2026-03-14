# Load .env before any LangChain/LangSmith imports so tracing env vars are set first
from dotenv import load_dotenv
load_dotenv()

import logging

import uvicorn
from fastapi import FastAPI

from api.routes import router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
)

app = FastAPI(
    title="Blog Writer AI",
    description=(
        "Multi-step AI blog generation pipeline: topic analysis → outline → "
        "Perplexity research → GPT-4o writing → assembled markdown with references."
    ),
    version="0.1.0",
)

app.include_router(router)


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
