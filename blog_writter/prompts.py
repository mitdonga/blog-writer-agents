from langchain_core.prompts import ChatPromptTemplate

# ---------------------------------------------------------------------------
# Step 1 — Analyze the topic deeply before outlining
# ---------------------------------------------------------------------------
TOPIC_ANALYSIS_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        (
            "You are an expert content strategist and senior blogger with 15+ years of experience "
            "producing authoritative, widely-shared articles. Your analyses are thorough, insightful, "
            "and directly actionable for a writing team."
        ),
    ),
    (
        "human",
        (
            "Analyze the following blog topic in depth so that a writer can produce an outstanding post.\n\n"
            "Topic: {topic}\n"
            "Target Audience: {target_audience}\n"
            "Tone: {tone}\n\n"
            "Your analysis must cover:\n"
            "1. Core message and purpose — what should the reader take away?\n"
            "2. Why this topic matters NOW — current relevance, trends, or urgency\n"
            "3. Key sub-topics and angles that must be covered for completeness\n"
            "4. What the target audience already knows vs. what they need to learn\n"
            "5. Important questions this post must answer\n"
            "6. Unique perspectives or insights that will make this post stand out\n"
            "7. Key facts, statistics, or recent developments to highlight\n"
            "8. Common misconceptions to address\n\n"
            "Write a comprehensive analysis. Be specific — generic observations are not useful."
        ),
    ),
])

# ---------------------------------------------------------------------------
# Step 2 — Generate the structured outline as strict JSON
# ---------------------------------------------------------------------------
OUTLINE_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        (
            "You are an expert content architect. You create structured, SEO-optimised blog outlines "
            "that flow logically, cover the topic comprehensively, and keep readers engaged. "
            "You always return valid JSON and nothing else."
        ),
    ),
    (
        "human",
        (
            "Based on the topic analysis below, create a detailed blog outline.\n\n"
            "Topic: {topic}\n\n"
            "Topic Analysis:\n{topic_analysis}\n\n"
            "Create a JSON array of 5–8 body sections (introduction and conclusion are NOT included here — "
            "they will be written separately during assembly).\n\n"
            "Each section object must have exactly these keys:\n"
            "  - \"title\"          : Clear, descriptive, SEO-friendly section heading\n"
            "  - \"description\"    : 2–3 sentences on what this section covers and why it matters\n"
            "  - \"research_query\" : A specific, targeted search query to find the most current and "
            "                         relevant information for this section. Include the year or 'latest' "
            "                         to surface up-to-date results.\n\n"
            "Return ONLY a valid JSON array — no markdown fences, no explanation, no extra text."
        ),
    ),
])

# ---------------------------------------------------------------------------
# Step 3 — Write a single blog section using research findings
# ---------------------------------------------------------------------------
SECTION_WRITE_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        (
            "You are an expert blogger and subject-matter communicator. "
            "You write detailed, engaging, well-structured blog sections that are grounded in research, "
            "provide real value to the reader, and maintain a consistent voice throughout."
        ),
    ),
    (
        "human",
        (
            "Write a detailed blog section using the research provided.\n\n"
            "Blog Topic: {topic}\n"
            "Section Title: {section_title}\n"
            "Section Goal: {section_description}\n"
            "Target Audience: {target_audience}\n"
            "Tone: {tone}\n\n"
            "--- RESEARCH FINDINGS ---\n"
            "{research_content}\n"
            "--- END RESEARCH ---\n\n"
            "--- SOURCE URLs (use these as inline hyperlinks) ---\n"
            "{citations}\n"
            "--- END SOURCES ---\n\n"
            "Writing instructions:\n"
            "- Write 4–6 well-developed paragraphs (not bullet lists unless genuinely appropriate)\n"
            "- Incorporate specific facts, statistics, and examples from the research naturally\n"
            "- Maintain the '{tone}' tone throughout\n"
            "- Make the content actionable and valuable for '{target_audience}'\n"
            "- Wherever you state a researched fact, statistic, or claim, hyperlink the relevant "
            "  word or short phrase directly to the most appropriate source URL from the list above. "
            "  Use standard markdown link syntax: [anchor text](url). "
            "  Spread the links naturally — do not dump all URLs in one place.\n"
            "- Do NOT include the section heading — only the body content\n"
            "- Do NOT add a references list — that is handled separately\n\n"
            "Write the section now:"
        ),
    ),
])

# ---------------------------------------------------------------------------
# Step 4 — Assemble all sections into a cohesive, publication-ready post
# ---------------------------------------------------------------------------
ASSEMBLY_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        (
            "You are a senior editor and expert blogger. "
            "You take a set of researched section drafts and assemble them into a single, polished, "
            "publication-ready blog post. You craft compelling introductions and conclusions, "
            "ensure smooth transitions, and maintain a consistent voice and narrative arc throughout."
        ),
    ),
    (
        "human",
        (
            "Assemble a complete, polished blog post from the section drafts below.\n\n"
            "Topic: {topic}\n"
            "Target Audience: {target_audience}\n"
            "Tone: {tone}\n\n"
            "Section overview:\n{outline_summary}\n\n"
            "--- SECTION DRAFTS ---\n"
            "{section_drafts}\n"
            "--- END DRAFTS ---\n\n"
            "Assembly instructions:\n"
            "1. Create a compelling, SEO-friendly blog title (use `# Title` at the very top)\n"
            "2. Write a strong introduction (3–4 paragraphs) that:\n"
            "   - Opens with a hook (striking fact, question, or scenario)\n"
            "   - Establishes why this topic matters right now\n"
            "   - Previews what the reader will learn\n"
            "   Use `## Introduction` as the heading.\n"
            "3. Include each section in order, using `## Section Title` headings\n"
            "4. Add 1–2 sentence transitions between sections where needed to maintain narrative flow\n"
            "5. Write a strong conclusion (2–3 paragraphs) that:\n"
            "   - Synthesises the key insights\n"
            "   - Offers a forward-looking perspective\n"
            "   - Ends with a clear call to action or thought-provoking closing\n"
            "   Use `## Conclusion` as the heading.\n"
            "6. Maintain the '{tone}' tone consistently throughout\n"
            "7. Do NOT include a References section — that will be appended automatically\n\n"
            "Return only the complete markdown blog post:"
        ),
    ),
])
