"""
crew.py - Crew configuration and orchestration.

Uses a hierarchical process with a manager agent to coordinate
the researcher, writer, editor, and SEO optimizer.
"""

import logging
import time
from pathlib import Path
from datetime import datetime

from crewai import Crew, Process
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama

from config import settings
from agents import build_agents
from tasks import build_tasks

logger = logging.getLogger(__name__)


def _get_manager_llm():
    """Return LLM for the manager agent (uses same provider as other agents)."""
    if settings.MODEL_PROVIDER.lower() == "ollama":
        return ChatOllama(
            model=settings.OLLAMA_MODEL,
            base_url=settings.OLLAMA_BASE_URL,
        )
    return ChatOpenAI(
        model=settings.OPENAI_MODEL,
        api_key=settings.OPENAI_API_KEY,
        temperature=0.3,  # Manager needs to be more deterministic
    )


def _slugify(text: str) -> str:
    """Convert a topic string to a filesystem-safe slug."""
    import re
    slug = text.lower().strip()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_]+", "-", slug)
    slug = re.sub(r"-+", "-", slug)
    return slug[:80]


def step_callback(step_output) -> None:
    """Log each agent step for observability."""
    logger.info(
        "[STEP] Agent: %s | Tool: %s",
        getattr(step_output, "agent", "unknown"),
        getattr(step_output, "tool", "none"),
    )


def task_callback(task_output) -> None:
    """Log task completions and save intermediate outputs."""
    task_name = getattr(task_output, "name", "unknown_task")
    logger.info("[TASK COMPLETE] %s", task_name)


def run_crew(topic: str, verbose: bool = True) -> dict:
    """
    Build and run the full crew for a given topic.

    Args:
        topic:   The subject to research and write about.
        verbose: Whether to print agent thoughts to stdout.

    Returns:
        dict with keys: result, brief, draft, edited, final, elapsed_seconds
    """
    logger.info("=" * 60)
    logger.info("Starting crew run for topic: %s", topic)
    logger.info("=" * 60)

    # Validate settings before starting
    settings.validate()

    # Build components
    agents = build_agents()
    tasks = build_tasks(agents, topic)

    # Unpack tasks for result extraction
    research_task, writing_task, editing_task, seo_task = tasks

    # ------------------------------------------------------------------
    # Crew with hierarchical process (manager coordinates agents)
    # ------------------------------------------------------------------
    crew = Crew(
        agents=list(agents.values()),
        tasks=tasks,
        process=Process.sequential,  # Sequential ensures strict task chaining
        verbose=verbose,
        manager_llm=_get_manager_llm(),
        step_callback=step_callback,
        task_callback=task_callback,
    )

    start_time = time.time()

    try:
        result = crew.kickoff()
    except Exception as exc:
        logger.error("Crew execution failed: %s", exc, exc_info=True)
        raise

    elapsed = time.time() - start_time
    logger.info("Crew finished in %.1f seconds.", elapsed)

    # ------------------------------------------------------------------
    # Extract intermediate outputs
    # ------------------------------------------------------------------
    outputs = {
        "brief": _safe_output(research_task),
        "draft": _safe_output(writing_task),
        "edited": _safe_output(editing_task),
        "final": str(result),
        "elapsed_seconds": round(elapsed, 1),
    }

    # ------------------------------------------------------------------
    # Persist outputs
    # ------------------------------------------------------------------
    _save_outputs(topic, outputs)

    return outputs


def _safe_output(task) -> str:
    """Safely extract task output string."""
    try:
        out = task.output
        if out is None:
            return ""
        return str(out.raw) if hasattr(out, "raw") else str(out)
    except Exception:
        return ""


def _save_outputs(topic: str, outputs: dict) -> None:
    """Save all intermediate and final outputs to the output directory."""
    slug = _slugify(topic)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_dir = settings.OUTPUT_DIR / f"{slug}_{timestamp}"
    base_dir.mkdir(parents=True, exist_ok=True)

    file_map = {
        "brief.md": outputs.get("brief", ""),
        "draft.md": outputs.get("draft", ""),
        "edited.md": outputs.get("edited", ""),
        "final.md": outputs.get("final", ""),
    }

    for filename, content in file_map.items():
        path = base_dir / filename
        try:
            path.write_text(content, encoding="utf-8")
            logger.info("Saved: %s", path)
        except OSError as exc:
            logger.error("Failed to save %s: %s", path, exc)

    # Write a run metadata file
    meta_path = base_dir / "run_info.txt"
    meta_path.write_text(
        f"Topic: {topic}\n"
        f"Timestamp: {timestamp}\n"
        f"Elapsed: {outputs.get('elapsed_seconds', '?')}s\n"
        f"Model provider: {settings.MODEL_PROVIDER}\n",
        encoding="utf-8",
    )
    logger.info("All outputs saved to: %s", base_dir)
