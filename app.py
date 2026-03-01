"""
app.py - Streamlit UI for the multi-agent content generation system.

Run with:
    streamlit run app.py
"""

import sys
import time
import logging
from pathlib import Path

import streamlit as st

# ── Page Config (must be first Streamlit call) ──────────────────────────────
st.set_page_config(
    page_title="AI Content Studio",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/emoji/96/robot-emoji.png", width=80)
    st.title("AI Content Studio")
    st.markdown("*Powered by CrewAI*")
    st.divider()

    st.subheader("⚙️ Settings")
    provider = st.selectbox(
        "LLM Provider",
        options=["openai", "ollama"],
        index=0,
        help="Select the AI provider. Ollama runs locally; OpenAI requires an API key.",
    )

    openai_key = ""
    openai_model = "gpt-4o-mini"
    ollama_model = "llama3"
    serper_key = ""

    if provider == "openai":
        openai_key = st.text_input(
            "OpenAI API Key",
            type="password",
            placeholder="sk-...",
            help="Your OpenAI API key",
        )
        openai_model = st.selectbox(
            "Model",
            ["gpt-4o-mini", "gpt-4o", "gpt-4-turbo"],
            index=0,
        )
    else:
        ollama_model = st.text_input(
            "Ollama Model",
            value="llama3",
            help="Name of the local Ollama model",
        )

    serper_key = st.text_input(
        "Serper API Key",
        type="password",
        placeholder="Your Serper.dev key",
        help="Required for web search. Get one free at serper.dev",
    )

    st.divider()
    st.caption("🔒 Keys are never stored and only used during generation.")


# ── Main UI ───────────────────────────────────────────────────────────────────
st.title("🤖 Multi-Agent Article Generator")
st.markdown(
    "Enter a topic below and our AI crew — **Researcher → Writer → Editor → SEO Optimizer** "
    "— will collaborate to produce a publication-ready article."
)

topic = st.text_input(
    "Article Topic",
    placeholder="e.g. The Future of Quantum Computing",
    max_chars=200,
)

example_topics = [
    "Artificial Intelligence in Healthcare",
    "The Rise of Remote Work",
    "Climate Change Solutions",
]
st.caption("Example topics: " + " · ".join(f"`{t}`" for t in example_topics))

col1, col2 = st.columns([1, 4])
with col1:
    generate_btn = st.button("🚀 Generate Article", type="primary", use_container_width=True)

# ── Generation ────────────────────────────────────────────────────────────────
if generate_btn:
    if not topic.strip():
        st.error("Please enter a topic before generating.")
        st.stop()

    # Apply settings to environment so config.py picks them up
    import os
    os.environ["MODEL_PROVIDER"] = provider
    if provider == "openai":
        if not openai_key:
            st.error("Please enter your OpenAI API key in the sidebar.")
            st.stop()
        os.environ["OPENAI_API_KEY"] = openai_key
        os.environ["OPENAI_MODEL"] = openai_model
    else:
        os.environ["OLLAMA_MODEL"] = ollama_model

    if serper_key:
        os.environ["SERPER_API_KEY"] = serper_key

    # Force config reload
    import importlib
    import config
    importlib.reload(config)
    from config import settings

    # ── Progress UI
    progress_bar = st.progress(0, text="Initializing crew...")
    status_area = st.empty()
    tabs = st.tabs(["📋 Research Brief", "✍️ Draft", "✏️ Edited", "🏆 Final Article", "📊 Run Info"])

    def update_progress(pct: int, msg: str) -> None:
        progress_bar.progress(pct, text=msg)
        status_area.info(f"⏳ {msg}")

    try:
        update_progress(5, "Building agents…")
        from crew import run_crew

        start = time.time()
        update_progress(15, "Researcher is browsing the web…")

        # Run in a try/except to surface errors gracefully
        outputs = run_crew(topic=topic.strip(), verbose=False)

        elapsed = outputs.get("elapsed_seconds", round(time.time() - start, 1))
        update_progress(100, "Done! ✅")
        status_area.success(f"✅ Article generated in {elapsed}s")

        # ── Display outputs in tabs
        with tabs[0]:
            st.markdown("### Research Brief")
            st.markdown(outputs.get("brief", "*No brief available.*"))

        with tabs[1]:
            st.markdown("### Draft Article")
            st.markdown(outputs.get("draft", "*No draft available.*"))

        with tabs[2]:
            st.markdown("### Edited Article")
            st.markdown(outputs.get("edited", "*No edited version available.*"))

        with tabs[3]:
            final_md = outputs.get("final", "*No final version available.*")
            st.markdown("### 🏆 Final SEO-Optimized Article")
            st.markdown(final_md)
            st.divider()
            st.download_button(
                label="⬇️ Download Final Article (Markdown)",
                data=final_md,
                file_name=f"{topic[:40].replace(' ', '_')}_final.md",
                mime="text/markdown",
            )

        with tabs[4]:
            st.markdown("### Run Information")
            st.json({
                "topic": topic,
                "provider": provider,
                "model": openai_model if provider == "openai" else ollama_model,
                "elapsed_seconds": elapsed,
                "output_dir": str(settings.OUTPUT_DIR),
            })

    except ValueError as exc:
        progress_bar.empty()
        status_area.error(f"❌ Configuration error: {exc}")
        st.error("Please check your API keys in the sidebar.")

    except Exception as exc:
        progress_bar.empty()
        status_area.error(f"❌ Generation failed: {exc}")
        logger.error("Streamlit generation error", exc_info=True)
        with st.expander("Error details"):
            st.exception(exc)
