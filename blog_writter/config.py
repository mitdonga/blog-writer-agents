import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY: str = os.getenv("OPEN_AI_API_KEY", "") or os.getenv("OPENAI_API_KEY", "")
PERPLEXITY_API_KEY: str = os.getenv("PERPLEXITY_API_KEY", "")

OPENAI_MODEL: str = "gpt-4o"
PERPLEXITY_MODEL: str = "sonar-pro"
PERPLEXITY_BASE_URL: str = "https://api.perplexity.ai"

BLOGS_DIR: Path = Path("blogs")

# Google OAuth / Drive
GOOGLE_OAUTH_CLIENT_ID: str = os.getenv("GOOGLE_OAUTH_CLIENT_ID", "")
GOOGLE_OAUTH_CLIENT_SECRET: str = os.getenv("GOOGLE_OAUTH_CLIENT_SECRET", "")
GOOGLE_DRIVE_FOLDER_ID: str = os.getenv("GOOGLE_DRIVE_FOLDER_ID", "")
GOOGLE_OAUTH_REDIRECT_URI: str = "http://localhost:8000/google_oauth/callback"
GOOGLE_TOKEN_FILE: Path = Path("google_token.json")
