import asyncio
import logging
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse

from api.jobs import create_job, job_store, run_graph
from api.models import (
    BlogFileInfo,
    BlogListResponse,
    GenerateBlogRequest,
    JobCreatedResponse,
    JobStatusResponse,
)
from blog_writter import config
from blog_writter.state import BlogState

logger = logging.getLogger(__name__)
router = APIRouter()


# ---------------------------------------------------------------------------
# POST /generate-blog
# Enqueue a blog-generation job and return immediately.
# ---------------------------------------------------------------------------
@router.post("/generate-blog", response_model=JobCreatedResponse, status_code=202)
async def generate_blog(request: GenerateBlogRequest) -> JobCreatedResponse:
    """
    Trigger async blog generation for the given topic.
    Returns a job_id immediately; use GET /jobs/{job_id} to poll progress.
    """
    initial_state = BlogState(
        topic=request.topic,
        tone=request.tone,
        target_audience=request.target_audience,
        topic_analysis="",
        outline=[],
        research_results={},
        section_drafts={},
        all_citations=[],
        final_blog="",
        blog_filename="",
        error=None,
    )

    job_id = create_job(request.topic)
    asyncio.create_task(run_graph(job_id, initial_state))

    logger.info("Blog job enqueued — job_id=%s topic=%r", job_id, request.topic)
    return JobCreatedResponse(job_id=job_id)


# ---------------------------------------------------------------------------
# GET /jobs/{job_id}
# Poll the status of a background generation job.
# ---------------------------------------------------------------------------
@router.get("/jobs/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str) -> JobStatusResponse:
    """
    Returns the current status and progress step for a blog-generation job.
    Poll until status is 'completed' or 'failed'.
    """
    job = job_store.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' not found.")

    return JobStatusResponse(**job)


# ---------------------------------------------------------------------------
# GET /blogs
# List all generated blog files.
# ---------------------------------------------------------------------------
@router.get("/blogs", response_model=BlogListResponse)
async def list_blogs() -> BlogListResponse:
    """List all markdown blog files saved under /blogs/."""
    blogs_dir = config.BLOGS_DIR
    if not blogs_dir.exists():
        return BlogListResponse(total=0, blogs=[])

    files: list[BlogFileInfo] = []
    for path in sorted(blogs_dir.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True):
        stat = path.stat()
        files.append(
            BlogFileInfo(
                filename=path.name,
                size_bytes=stat.st_size,
                created_at=datetime.fromtimestamp(stat.st_ctime, tz=timezone.utc).isoformat(),
            )
        )

    return BlogListResponse(total=len(files), blogs=files)


# ---------------------------------------------------------------------------
# GET /blogs/{filename}
# Return the raw markdown content of a specific blog file.
# ---------------------------------------------------------------------------
@router.get("/blogs/{filename}")
async def get_blog(filename: str) -> PlainTextResponse:
    """Return the raw markdown content of a blog post."""
    # Prevent path traversal
    if "/" in filename or "\\" in filename or ".." in filename:
        raise HTTPException(status_code=400, detail="Invalid filename.")

    filepath: Path = config.BLOGS_DIR / filename
    if not filepath.exists() or not filepath.is_file():
        raise HTTPException(status_code=404, detail=f"Blog '{filename}' not found.")

    content = filepath.read_text(encoding="utf-8")
    return PlainTextResponse(content=content, media_type="text/markdown")
