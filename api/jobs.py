import asyncio
import logging
from datetime import datetime, timezone
from typing import Literal, Optional, TypedDict
from uuid import uuid4

from blog_writter.graph import blog_graph
from blog_writter.state import BlogState

logger = logging.getLogger(__name__)

# Human-readable labels shown in the status polling endpoint
STEP_LABELS: dict[str, str] = {
    "analyze_topic": "Analyzing topic",
    "create_outline": "Creating outline",
    "research_sections": "Researching sections via Perplexity",
    "write_sections": "Writing section content",
    "assemble_blog": "Assembling blog post",
    "save_blog": "Uploading blog to Google Drive",
}


class JobStatus(TypedDict):
    job_id: str
    status: Literal["pending", "running", "completed", "failed"]
    topic: str
    current_step: str
    blog_filename: Optional[str]
    drive_link: Optional[str]
    error: Optional[str]
    created_at: str
    completed_at: Optional[str]


# In-memory store — sufficient for a single-process server
job_store: dict[str, JobStatus] = {}


def create_job(topic: str) -> str:
    """Register a new job and return its ID."""
    job_id = str(uuid4())
    job_store[job_id] = JobStatus(
        job_id=job_id,
        status="pending",
        topic=topic,
        current_step="Queued",
        blog_filename=None,
        drive_link=None,
        error=None,
        created_at=datetime.now(timezone.utc).isoformat(),
        completed_at=None,
    )
    return job_id


async def run_graph(job_id: str, initial_state: BlogState) -> None:
    """
    Run the LangGraph blog-generation pipeline in the background.
    Updates job_store at each node transition so callers can poll progress.
    """
    job_store[job_id]["status"] = "running"
    blog_filename: Optional[str] = None
    drive_link: Optional[str] = None

    try:
        # stream_mode="updates" yields {node_name: {partial_state_updates}} after each node
        async for chunk in blog_graph.astream(initial_state, stream_mode="updates"):
            for node_name, node_output in chunk.items():
                label = STEP_LABELS.get(node_name, node_name)
                job_store[job_id]["current_step"] = label
                logger.info("[job=%s] Completed node: %s", job_id, node_name)

                if isinstance(node_output, dict):
                    if "blog_filename" in node_output:
                        blog_filename = node_output["blog_filename"]
                    if "drive_link" in node_output:
                        drive_link = node_output["drive_link"]

        job_store[job_id]["status"] = "completed"
        job_store[job_id]["blog_filename"] = blog_filename
        job_store[job_id]["drive_link"] = drive_link
        job_store[job_id]["current_step"] = "Done"
        job_store[job_id]["completed_at"] = datetime.now(timezone.utc).isoformat()
        logger.info("[job=%s] Completed — file: %s link: %s", job_id, blog_filename, drive_link)

    except asyncio.CancelledError:
        job_store[job_id]["status"] = "failed"
        job_store[job_id]["error"] = "Job was cancelled."
        job_store[job_id]["current_step"] = "Cancelled"
        logger.warning("[job=%s] Cancelled", job_id)
        raise

    except Exception as exc:
        job_store[job_id]["status"] = "failed"
        job_store[job_id]["error"] = str(exc)
        job_store[job_id]["current_step"] = "Failed"
        logger.exception("[job=%s] Failed: %s", job_id, exc)
