# Blog Writer AI

A multi-agent blog generation pipeline powered by **LangGraph**, **GPT-4o**, and **Perplexity**. Given a topic, it autonomously researches, outlines, writes, and uploads a publication-ready markdown blog post to Google Drive.

## How it works

Each blog post is produced by a 6-node LangGraph pipeline:

```
Topic → Analyze → Outline → Research → Write → Assemble → Save to Drive
```

| Step | Node | What it does |
|------|------|-------------|
| 1 | `analyze_topic` | Builds a deep writing brief from the topic, tone, and audience |
| 2 | `create_outline` | Produces a structured JSON outline with section titles and research queries |
| 3 | `research_sections` | Queries Perplexity `sonar-pro` per section for up-to-date facts and citations |
| 4 | `write_sections` | Writes detailed content for each section using GPT-4o |
| 5 | `assemble_blog` | Merges all sections into a cohesive, publication-ready markdown post |
| 6 | `save_blog` | Uploads the final markdown to a Google Drive folder and returns the link |

Generation runs fully in the background — submit a job and poll for completion.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/generate-blog` | Start async blog generation, returns a `job_id` |
| `GET` | `/jobs/{job_id}` | Poll job status (`pending` / `running` / `completed` / `failed`) |
| `GET` | `/blogs` | List all generated blog files |
| `GET` | `/blogs/{filename}` | Retrieve raw markdown of a specific blog |
| `GET` | `/google_oauth/authorize` | Start Google Drive OAuth flow |
| `GET` | `/google_oauth/callback` | OAuth callback (handled automatically by Google) |

### Generate a blog

```bash
curl -X POST http://localhost:8000/generate-blog \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "The future of edge computing",
    "tone": "professional",
    "target_audience": "software engineers"
  }'
```

Response:
```json
{ "job_id": "abc123", "status": "pending", "message": "Blog generation started in the background." }
```

### Poll for completion

```bash
curl http://localhost:8000/jobs/abc123
```

```json
{
  "job_id": "abc123",
  "status": "completed",
  "topic": "The future of edge computing",
  "current_step": "done",
  "blog_filename": "the-future-of-edge-computing_20260414_095548.md",
  "drive_link": "https://drive.google.com/file/d/.../view",
  "created_at": "...",
  "completed_at": "..."
}
```

## Setup

### Prerequisites

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) (recommended) or pip

### Install dependencies

```bash
uv sync
```

### Environment variables

Create a `.env` file in the project root:

```env
# OpenAI
OPENAI_API_KEY=sk-...

# Perplexity
PERPLEXITY_API_KEY=pplx-...

# Google Drive OAuth
GOOGLE_OAUTH_CLIENT_ID=...
GOOGLE_OAUTH_CLIENT_SECRET=...
GOOGLE_DRIVE_FOLDER_ID=...   # ID of the Drive folder to save blogs into
```

To get Google credentials, create an OAuth 2.0 **Web application** client in the [Google Cloud Console](https://console.cloud.google.com/) and add `http://localhost:8000/google_oauth/callback` as an authorised redirect URI.

### Authenticate Google Drive

Start the server, then open the following URL in your browser once:

```
http://localhost:8000/google_oauth/authorize
```

After granting access, credentials are stored in `google_token.json` and reused automatically (with auto-refresh on expiry).

### Run the server

```bash
python main.py
```

The API is available at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

## Project structure

```
blog-writter/
├── main.py                  # FastAPI app entry point
├── api/
│   ├── routes.py            # All HTTP endpoints
│   ├── models.py            # Pydantic request / response models
│   └── jobs.py              # In-memory job store and background runner
├── blog_writter/
│   ├── graph.py             # LangGraph pipeline definition
│   ├── nodes.py             # The 6 pipeline nodes
│   ├── prompts.py           # LangChain prompt templates
│   ├── state.py             # BlogState TypedDict
│   ├── tools.py             # Perplexity research tool
│   ├── google_drive.py      # Google Drive OAuth + upload
│   └── config.py            # Env var loading
└── blogs/                   # Local copies of generated posts
```
