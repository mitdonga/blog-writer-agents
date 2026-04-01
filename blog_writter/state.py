from typing import Optional, TypedDict


class ResearchResult(TypedDict):
    content: str        # Research summary text from Perplexity
    citations: list[str]  # Source URLs returned by Perplexity


class BlogState(TypedDict):
    # Inputs
    topic: str
    tone: str
    target_audience: str

    # Pipeline outputs (populated progressively)
    topic_analysis: str                         # Step 1: deep topic understanding
    outline: list[dict]                         # Step 2: [{title, description, research_query}]
    research_results: dict[str, ResearchResult] # Step 3: section_title -> research
    section_drafts: dict[str, str]              # Step 4: section_title -> written content
    all_citations: list[str]                    # Deduplicated source URLs from all research
    final_blog: str                             # Step 5: assembled markdown with references
    blog_filename: str                          # Step 6: filename uploaded to Google Drive
    drive_link: str                             # Step 6: Google Drive webViewLink

    # Error tracking
    error: Optional[str]
