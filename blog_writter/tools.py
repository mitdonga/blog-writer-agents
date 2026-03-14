import logging

import httpx

from blog_writter import config
from blog_writter.state import ResearchResult

logger = logging.getLogger(__name__)


async def research_with_perplexity(query: str) -> ResearchResult:
    """
    Query Perplexity's sonar-pro model for up-to-date web research.
    Returns the research summary text and the source citation URLs.
    """
    headers = {
        "Authorization": f"Bearer {config.PERPLEXITY_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": config.PERPLEXITY_MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a research assistant. Provide a comprehensive, factual, and "
                    "up-to-date summary on the given topic. Include specific data, statistics, "
                    "expert opinions, and recent developments. Cite your sources inline."
                ),
            },
            {"role": "user", "content": query},
        ],
        "return_citations": True,
    }

    async with httpx.AsyncClient(timeout=90.0) as client:
        response = await client.post(
            f"{config.PERPLEXITY_BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
        )
        response.raise_for_status()
        data = response.json()

    content: str = data["choices"][0]["message"]["content"]
    citations: list[str] = data.get("citations", [])

    logger.info("Perplexity research complete — %d citations retrieved", len(citations))

    return ResearchResult(content=content, citations=citations)
