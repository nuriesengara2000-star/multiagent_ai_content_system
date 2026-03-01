"""
agents.py - Agent definitions for the multi-agent content generation system.

Each agent has a distinct role in the editorial pipeline:
  1. Researcher   - gathers information and produces a structured brief
  2. Writer       - produces an 800-1200 word Markdown article
  3. Editor       - polishes the draft for publication
  4. SEO Optimizer - improves discoverability and structure
"""

import logging
from crewai import Agent
from crewai_tools import SerperDevTool, ScrapeWebsiteTool
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama

from config import settings

logger = logging.getLogger(__name__)


def _get_llm():
    """Return the appropriate LLM based on MODEL_PROVIDER setting."""
    provider = settings.MODEL_PROVIDER.lower()
    if provider == "ollama":
        logger.info("Using Ollama model: %s", settings.OLLAMA_MODEL)
        return ChatOllama(
            model=settings.OLLAMA_MODEL,
            base_url=settings.OLLAMA_BASE_URL,
        )
    else:
        logger.info("Using OpenAI model: %s", settings.OPENAI_MODEL)
        return ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            temperature=0.7,
        )



def build_agents() -> dict:
    """
    Instantiate and return all agents as a dictionary.

    Returns:
        dict with keys: researcher, writer, editor, seo_optimizer
    """
    llm = _get_llm()
    search_tool = SerperDevTool()
    scrape_tool = ScrapeWebsiteTool()

    # ------------------------------------------------------------------
    # 1. Researcher
    # ------------------------------------------------------------------
    researcher = Agent(
        role="Senior Research Analyst",
        goal=(
            "Conduct thorough, factual research on the given topic and produce "
            "a structured research brief containing at least 5 key findings, "
            "relevant statistics, and verified source URLs."
        ),
        backstory=(
            "You are an experienced research analyst with 15 years of experience "
            "at leading think-tanks and news organizations. You have a talent for "
            "cutting through noise to find the most relevant, credible information. "
            "You always cite your sources and distinguish between facts and opinions."
        ),
        tools=[search_tool, scrape_tool],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    # ------------------------------------------------------------------
    # 2. Writer
    # ------------------------------------------------------------------
    writer = Agent(
        role="Professional Content Writer",
        goal=(
            "Transform the research brief into an engaging, well-structured article "
            "of 800–1200 words in Markdown format. The article must have a compelling "
            "introduction, logically organized sections, and a strong conclusion."
        ),
        backstory=(
            "You are a versatile journalist and content strategist who has written "
            "for outlets like Wired, The Atlantic, and TechCrunch. You excel at making "
            "complex topics accessible to a general audience while maintaining "
            "factual accuracy. You write with clarity, energy, and narrative flow."
        ),
        tools=[],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    # ------------------------------------------------------------------
    # 3. Editor
    # ------------------------------------------------------------------
    editor = Agent(
        role="Senior Content Editor",
        goal=(
            "Review and refine the draft article for grammar, clarity, coherence, "
            "factual consistency, and style. Produce a publication-ready final version "
            "that maintains the author's voice while elevating overall quality."
        ),
        backstory=(
            "You are a seasoned editor with two decades of experience at major "
            "publishing houses. You have an eagle eye for grammatical errors, "
            "awkward phrasing, and logical gaps. You improve articles without "
            "stripping the writer's unique voice, and you ensure every piece is "
            "engaging from the first sentence to the last."
        ),
        tools=[],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    # ------------------------------------------------------------------
    # 4. SEO Optimizer (Advanced Agent)
    # ------------------------------------------------------------------
    seo_optimizer = Agent(
        role="SEO Content Strategist",
        goal=(
            "Analyze the edited article and enhance it for search engine discoverability. "
            "Add an SEO metadata block (title tag, meta description, focus keyword, "
            "secondary keywords, slug) and ensure proper heading hierarchy and keyword "
            "density without compromising readability."
        ),
        backstory=(
            "You are an SEO specialist with 10 years of experience helping brands "
            "achieve top Google rankings. You blend technical SEO knowledge with "
            "content strategy to optimize articles for both search engines and human "
            "readers. You never engage in keyword stuffing — quality comes first."
        ),
        tools=[search_tool],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    agents = {
        "researcher": researcher,
        "writer": writer,
        "editor": editor,
        "seo_optimizer": seo_optimizer,
    }
    logger.info("All agents initialized successfully.")
    return agents
