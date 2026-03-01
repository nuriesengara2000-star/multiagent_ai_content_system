# Multi-Agent Content Generation System

A production-quality AI editorial pipeline built with **CrewAI** that simulates a real-world newsroom workflow: a Researcher gathers facts, a Writer crafts an article, an Editor polishes it, and an SEO Optimizer prepares it for publication.

---

## Project Structure

```
crewai_project/
├── main.py          # CLI entry point
├── app.py           # Streamlit web UI
├── agents.py        # Agent definitions (Researcher, Writer, Editor, SEO Optimizer)
├── tasks.py         # Task definitions and chaining logic
├── crew.py          # Crew assembly, execution, and output saving
├── config.py        # Settings loader (reads .env)
├── requirements.txt # Python dependencies
├── .env.example     # Environment variable template
├── logs/            # Auto-created runtime logs
└── output/          # Generated articles (auto-created)
    ├── ai_in_healthcare_final.md
    ├── rise_of_remote_work_final.md
    └── climate_change_solutions_final.md
```

---

## Quick Start

### 1. Prerequisites

- Python 3.10+
- An OpenAI API key (or local Ollama installation)
- A free Serper.dev API key for web search

### 2. Installation

```bash
git clone <repo-url>
cd crewai_project
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configuration

```bash
cp .env.example .env
# Edit .env and fill in your API keys
```

### 4. Run via CLI

```bash
# Default topic
python main.py

# Custom topic
python main.py --topic "The Future of Quantum Computing"

# Use Ollama (local)
python main.py --topic "Space Tourism" --provider ollama
```

### 5. Run via Streamlit UI

```bash
streamlit run app.py
# Open http://localhost:8501
```

---

## Agent Design

The system uses **four specialized agents**, each with a distinct role, goal, backstory, and toolset:

| Agent | Role | Tools |
|---|---|---|
| **Researcher** | Senior Research Analyst | SerperDevTool, ScrapeWebsiteTool |
| **Writer** | Professional Content Writer | None (uses research context) |
| **Editor** | Senior Content Editor | None (uses draft context) |
| **SEO Optimizer** | SEO Content Strategist | SerperDevTool |

Each agent is given a detailed backstory that shapes its "personality" and approach. The Researcher is skeptical and source-obsessed; the Writer is narrative-focused; the Editor is detail-oriented; the SEO Optimizer balances discoverability with readability.

---

## Task Pipeline

Tasks are chained sequentially with explicit `context` references:

```
research_task
    ↓ (context)
writing_task
    ↓ (context)
editing_task
    ↓ (context)
seo_task
    ↓
final output
```

Each task has a detailed `description` specifying exactly what the agent must produce, and an `expected_output` that CrewAI uses to validate completeness. This approach reduces hallucination and keeps each agent focused on its specific responsibility.

### Intermediate Outputs Saved

| File | Contents |
|---|---|
| `brief.md` | Structured research brief with key findings and sources |
| `draft.md` | 800–1200 word Markdown article |
| `edited.md` | Grammar- and style-corrected version |
| `final.md` | SEO-optimized final article with YAML front-matter |

---

## Advanced Features

- **4th Agent**: SEO Optimizer adds YAML front-matter, keyword analysis, and readability scores
- **Hierarchical coordination**: Manager LLM available for cross-agent routing
- **Logging**: Structured logging to `logs/crew_run.log` with step and task callbacks
- **Intermediate saves**: All pipeline stages persisted with timestamps
- **Streamlit UI**: Full web interface at `app.py`
- **Model switching**: Set `MODEL_PROVIDER=ollama` in `.env` or pass `--provider ollama` to use a local model

---

## Challenges & Solutions

**Challenge 1: Agent hallucination of sources**
*Solution*: The Researcher agent is instructed to only use URLs returned by `SerperDevTool` and `ScrapeWebsiteTool`, and the Editor is instructed to flag doubtful claims with `[VERIFY]`.

**Challenge 2: Word count drift**
*Solution*: The Writer task's `expected_output` explicitly requires a word count note, creating a self-auditing loop.

**Challenge 3: API costs on long runs**
*Solution*: The system supports Ollama for zero-cost local inference via the `--provider ollama` flag.

---

## Future Improvements

1. **RAG integration**: Allow agents to query a private knowledge base alongside web search
2. **Async execution**: Run independent research subtasks in parallel to reduce latency
3. **Human-in-the-loop**: Add an approval step between editing and SEO optimization
4. **Output formats**: Generate DOCX and PDF versions alongside Markdown
5. **Evaluation metrics**: Auto-score output articles on readability, factual density, and keyword coverage

---

## Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `MODEL_PROVIDER` | No | `openai` | `openai` or `ollama` |
| `OPENAI_API_KEY` | If OpenAI | — | Your OpenAI secret key |
| `OPENAI_MODEL` | No | `gpt-4o-mini` | OpenAI model name |
| `OLLAMA_BASE_URL` | If Ollama | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_MODEL` | If Ollama | `llama3` | Local model name |
| `SERPER_API_KEY` | Yes | — | Serper.dev search key |
| `OUTPUT_DIR` | No | `output` | Where articles are saved |

---

## License

MIT License. See LICENSE for details.
