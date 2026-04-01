from typing import Literal, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Request
# ---------------------------------------------------------------------------
class GenerateBlogRequest(BaseModel):
    topic: str = Field(..., description="The blog topic to write about", min_length=3)
    tone: str = Field(
        default="professional",
        description="Writing tone (e.g. professional, casual, technical, conversational)",
    )
    target_audience: str = Field(
        default="general audience",
        description="Who the blog post is written for",
    )


# ---------------------------------------------------------------------------
# Responses
# ---------------------------------------------------------------------------
class JobCreatedResponse(BaseModel):
    job_id: str
    status: str = "pending"
    message: str = "Blog generation started in the background."


class JobStatusResponse(BaseModel):
    job_id: str
    status: Literal["pending", "running", "completed", "failed"]
    topic: str
    current_step: str
    blog_filename: Optional[str] = None
    drive_link: Optional[str] = None
    error: Optional[str] = None
    created_at: str
    completed_at: Optional[str] = None


class BlogFileInfo(BaseModel):
    filename: str
    size_bytes: int
    created_at: str


class BlogListResponse(BaseModel):
    total: int
    blogs: list[BlogFileInfo]
