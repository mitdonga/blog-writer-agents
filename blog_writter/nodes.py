import asyncio
import json
import logging
import re
from datetime import datetime

from langchain_openai import ChatOpenAI

from blog_writter import config
from blog_writter.google_drive import upload_markdown_to_drive
from blog_writter.prompts import (
    ASSEMBLY_PROMPT,
    OUTLINE_PROMPT,
    SECTION_WRITE_PROMPT,
    TOPIC_ANALYSIS_PROMPT,
)
from blog_writter.state import BlogState, ResearchResult
from blog_writter.tools import research_with_perplexity

logger = logging.getLogger(__name__)


def _llm(temperature: float = 0.7) -> ChatOpenAI:
    return ChatOpenAI(
        model=config.OPENAI_MODEL,
        api_key=config.OPENAI_API_KEY,  # type: ignore[arg-type]
        temperature=temperature,
    )


# ---------------------------------------------------------------------------
# Node 1 — Analyse the topic to build a deep writing brief
# ---------------------------------------------------------------------------
async def analyze_topic(state: BlogState) -> dict:
    logger.info("Node: analyze_topic — topic=%r", state["topic"])

    chain = TOPIC_ANALYSIS_PROMPT | _llm(temperature=0.7)
    result = await chain.ainvoke(
        {
            "topic": state["topic"],
            "target_audience": state["target_audience"],
            "tone": state["tone"],
        }
    )
    return {"topic_analysis": result.content}


# ---------------------------------------------------------------------------
# Node 2 — Create a structured section-by-section outline (JSON)
# ---------------------------------------------------------------------------
async def create_outline(state: BlogState) -> dict:
    logger.info("Node: create_outline")

    chain = OUTLINE_PROMPT | _llm(temperature=0.3)
    result = await chain.ainvoke(
        {
            "topic": state["topic"],
            "topic_analysis": state["topic_analysis"],
        }
    )

    raw = result.content.strip()
    # Strip markdown code fences if the model wraps its output
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    try:
        outline: list[dict] = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Failed to parse outline JSON: {exc}\nRaw output:\n{raw}") from exc

    logger.info("Outline created — %d sections", len(outline))
    return {"outline": outline}


# ---------------------------------------------------------------------------
# Node 3 — Research each section using Perplexity
# ---------------------------------------------------------------------------
async def research_sections(state: BlogState) -> dict:
    logger.info("Node: research_sections — %d sections to research", len(state["outline"]))

    research_results: dict[str, ResearchResult] = {}
    all_citations: list[str] = []
    seen_urls: set[str] = set()

    for section in state["outline"]:
        title: str = section["title"]
        query: str = section["research_query"]
        logger.info("  Researching: %r", title)

        result = await research_with_perplexity(query)
        research_results[title] = result

        for url in result["citations"]:
            if url not in seen_urls:
                seen_urls.add(url)
                all_citations.append(url)

    logger.info("Research complete — %d unique citations collected", len(all_citations))
    return {"research_results": research_results, "all_citations": all_citations}


# ---------------------------------------------------------------------------
# Node 4 — Write detailed content for each section
# ---------------------------------------------------------------------------
async def write_sections(state: BlogState) -> dict:
    logger.info("Node: write_sections — %d sections to write", len(state["outline"]))

    section_drafts: dict[str, str] = {}
    llm = _llm(temperature=0.7)

    for section in state["outline"]:
        title: str = section["title"]
        research_entry = state["research_results"].get(title, ResearchResult(content="", citations=[]))
        logger.info("  Writing section: %r", title)

        chain = SECTION_WRITE_PROMPT | llm
        result = await chain.ainvoke(
            {
                "topic": state["topic"],
                "section_title": title,
                "section_description": section["description"],
                "target_audience": state["target_audience"],
                "tone": state["tone"],
                "research_content": research_entry["content"] or "No research data available.",
            }
        )
        section_drafts[title] = result.content

    return {"section_drafts": section_drafts}


# ---------------------------------------------------------------------------
# Node 5 — Assemble into a cohesive, publication-ready blog post
# ---------------------------------------------------------------------------
async def assemble_blog(state: BlogState) -> dict:
    logger.info("Node: assemble_blog")

    outline_summary = "\n".join(
        f"- **{s['title']}**: {s['description']}" for s in state["outline"]
    )

    # Preserve the order of sections as defined in the outline
    ordered_drafts = "\n\n".join(
        f"## {s['title']}\n\n{state['section_drafts'].get(s['title'], '')}"
        for s in state["outline"]
    )

    chain = ASSEMBLY_PROMPT | _llm(temperature=0.7)
    result = await chain.ainvoke(
        {
            "topic": state["topic"],
            "target_audience": state["target_audience"],
            "tone": state["tone"],
            "outline_summary": outline_summary,
            "section_drafts": ordered_drafts,
        }
    )

    blog_content = result.content.strip()

    # Append a References / Further Reading section with all source URLs
    if state["all_citations"]:
        refs_lines = ["\n\n---\n\n## References & Further Reading\n"]
        for i, url in enumerate(state["all_citations"], start=1):
            refs_lines.append(f"{i}. [{url}]({url})")
        blog_content += "\n".join(refs_lines)

    return {"final_blog": blog_content}


# ---------------------------------------------------------------------------
# Node 6 — Upload the blog post to Google Drive
# ---------------------------------------------------------------------------
async def save_blog(state: BlogState) -> dict:
    logger.info("Node: save_blog — uploading to Google Drive")

    slug = re.sub(r"[^\w\s-]", "", state["topic"].lower())
    slug = re.sub(r"[\s_-]+", "-", slug).strip("-")[:60]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{slug}_{timestamp}.md"

    drive_link = await asyncio.to_thread(
        upload_markdown_to_drive, filename, state["final_blog"]
    )

    logger.info("Blog uploaded to Google Drive: %s", drive_link)
    return {"blog_filename": filename, "drive_link": drive_link}
