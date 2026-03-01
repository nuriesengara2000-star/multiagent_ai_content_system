"""
tasks.py - Task definitions for the multi-agent content generation system.

Task pipeline:
    research_task → writing_task → editing_task → seo_task

Each task explicitly passes its output as context to the next.
"""

import logging
from crewai import Task

logger = logging.getLogger(__name__)


def build_tasks(agents: dict, topic: str) -> list:
    """
    Create and chain all tasks for the given topic.

    Args:
        agents: dict returned by agents.build_agents()
        topic:  The subject the crew will research and write about.

    Returns:
        Ordered list [research_task, writing_task, editing_task, seo_task]
    """

    # ------------------------------------------------------------------
    # Task 1: Research
    # ------------------------------------------------------------------
    research_task = Task(
        description=(
            f"Research the topic: **{topic}**\n\n"
            "Your deliverable is a structured research brief in Markdown that includes:\n"
            "1. **Executive Summary** – 2-3 sentence overview of the topic.\n"
            "2. **Key Findings** – At least 5 distinct, factual findings with data/stats.\n"
            "3. **Trends & Developments** – Recent developments (past 12-24 months).\n"
            "4. **Expert Opinions** – Notable quotes or positions from credible sources.\n"
            "5. **Sources** – List of URLs with titles for each source used.\n\n"
            "Use web search to find up-to-date, credible information. "
            "Prioritize authoritative sources (academic papers, reputable news outlets, "
            "official reports). Every factual claim must have a source."
        ),
        expected_output=(
            "A well-structured Markdown research brief with:\n"
            "- Executive Summary section\n"
            "- At least 5 numbered Key Findings with statistics\n"
            "- Trends & Developments section\n"
            "- Expert Opinions section\n"
            "- Sources section with at least 5 URLs"
        ),
        agent=agents["researcher"],
    )

    # ------------------------------------------------------------------
    # Task 2: Writing
    # ------------------------------------------------------------------
    writing_task = Task(
        description=(
            f"Write a complete article on: **{topic}**\n\n"
            "Use the research brief provided as your sole source of facts. "
            "Follow these requirements exactly:\n"
            "- **Length**: 800–1200 words (count carefully)\n"
            "- **Format**: Markdown with proper headings (H1, H2, H3)\n"
            "- **Structure**: Compelling intro → 3-4 body sections → conclusion\n"
            "- **Tone**: Informative yet engaging; accessible to a general audience\n"
            "- **Style**: Active voice, varied sentence length, no jargon without explanation\n"
            "- **Accuracy**: Only use facts from the research brief; do not invent data\n\n"
            "Begin the article with a strong hook that draws readers in immediately. "
            "End with a forward-looking conclusion that leaves readers with a key takeaway."
        ),
        expected_output=(
            "A complete Markdown article between 800-1200 words with:\n"
            "- One H1 title\n"
            "- 3-4 H2 sections\n"
            "- Engaging introduction paragraph\n"
            "- Well-developed body paragraphs\n"
            "- Strong conclusion\n"
            "- Word count noted at the bottom"
        ),
        agent=agents["writer"],
        context=[research_task],
    )

    # ------------------------------------------------------------------
    # Task 3: Editing
    # ------------------------------------------------------------------
    editing_task = Task(
        description=(
            f"Edit and refine the article about: **{topic}**\n\n"
            "Review the draft article thoroughly and improve it on these dimensions:\n"
            "1. **Grammar & Mechanics** – Fix all errors in grammar, punctuation, spelling.\n"
            "2. **Clarity** – Eliminate ambiguous phrasing; ensure every sentence is clear.\n"
            "3. **Flow** – Improve transitions between paragraphs and sections.\n"
            "4. **Conciseness** – Remove redundant words/phrases without losing meaning.\n"
            "5. **Consistency** – Ensure consistent tone, tense, and terminology throughout.\n"
            "6. **Accuracy Check** – Flag (with [VERIFY] tag) any claims that seem doubtful.\n\n"
            "Preserve the writer's voice. Do not change the article's structure or add new "
            "factual claims. Deliver the complete edited article in Markdown."
        ),
        expected_output=(
            "A polished, publication-ready Markdown article with:\n"
            "- All grammatical and mechanical errors corrected\n"
            "- Improved sentence flow and transitions\n"
            "- No redundancy\n"
            "- [VERIFY] tags on any questionable claims\n"
            "- Preserved author voice\n"
            "- Editor's note at the bottom summarizing main changes"
        ),
        agent=agents["editor"],
        context=[writing_task],
    )

    # ------------------------------------------------------------------
    # Task 4: SEO Optimization (Advanced)
    # ------------------------------------------------------------------
    seo_task = Task(
        description=(
            f"Optimize the edited article on **{topic}** for search engines.\n\n"
            "Perform the following SEO enhancements:\n"
            "1. **Keyword Research** – Identify the primary focus keyword and 3-5 secondary keywords.\n"
            "2. **SEO Metadata Block** – Add a YAML front-matter block at the top with:\n"
            "   - `title`: SEO-optimized title (50-60 chars)\n"
            "   - `meta_description`: Compelling description (150-160 chars)\n"
            "   - `focus_keyword`: Primary keyword\n"
            "   - `secondary_keywords`: List of 3-5 terms\n"
            "   - `slug`: URL-friendly slug\n"
            "   - `reading_time`: Estimated reading time in minutes\n"
            "3. **Heading Optimization** – Ensure H1/H2/H3 headings contain target keywords naturally.\n"
            "4. **Internal Linking Suggestions** – Add 2-3 inline comments with `<!-- LINK: topic -->` "
            "   suggesting where internal links could be added.\n"
            "5. **Readability Score** – Add a note at the bottom with Flesch Reading Ease estimate "
            "   and Flesch-Kincaid Grade Level.\n\n"
            "Do NOT over-optimize. Keywords must appear naturally. Never sacrifice readability for SEO."
        ),
        expected_output=(
            "The final Markdown article with:\n"
            "- YAML front-matter SEO block\n"
            "- Optimized headings\n"
            "- Inline link suggestions\n"
            "- Readability metrics note\n"
            "- The complete article body (unchanged from editing stage except heading optimization)"
        ),
        agent=agents["seo_optimizer"],
        context=[editing_task],
    )

    tasks = [research_task, writing_task, editing_task, seo_task]
    logger.info("Tasks built for topic: %s", topic)
    return tasks
