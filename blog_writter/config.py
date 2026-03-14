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
