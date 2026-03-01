"""
main.py - Entry point for the multi-agent content generation system.

Usage:
    python main.py --topic "The Future of Quantum Computing"
    python main.py --topic "Climate Change Solutions" --provider openai
    python main.py --topic "The Rise of Remote Work" --provider ollama --quiet

Run `python main.py --help` for full options.
"""

import argparse
import logging
import sys
from pathlib import Path

from config import settings


def configure_logging(quiet: bool = False) -> None:
    """Set up structured logging to both console and file."""
    log_level = logging.WARNING if quiet else logging.INFO
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    logging.basicConfig(
        level=log_level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(log_dir / "crew_run.log", encoding="utf-8"),
        ],
    )


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Multi-Agent Content Generation System (CrewAI)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --topic "Artificial Intelligence in Healthcare"
  python main.py --topic "The Future of Electric Vehicles" --provider openai
  python main.py --topic "Blockchain Beyond Crypto" --provider ollama
        """,
    )
    parser.add_argument(
    "--topic",
    type=str,
    default=None,
    help="Topic for the article. If not provided, you will be prompted in the terminal.",
)
    parser.add_argument(
        "--provider",
        choices=["openai", "ollama"],
        default=None,
        help="Override MODEL_PROVIDER from .env (openai or ollama)",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Reduce log verbosity (only warnings and errors)",
    )
    return parser.parse_args()


def main() -> int:
    """Main entry point. Returns exit code (0 = success, 1 = failure)."""
    args = parse_args()
    configure_logging(quiet=args.quiet)
    logger = logging.getLogger(__name__)

    # Allow CLI override of provider
    if args.provider:
        settings.MODEL_PROVIDER = args.provider
        logger.info("Model provider overridden to: %s", args.provider)

    topic = (args.topic or "").strip()
    if not topic:
        print("📝 Введите тему статьи (например: AI in Healthcare):")
        topic = input("👉 Тема: ").strip()

    if not topic:
        logger.error("Topic cannot be empty.")
        return 1

    print("\n" + "=" * 64)
    print("  🤖  Multi-Agent Content Generation System")
    print("=" * 64)
    print(f"  Topic   : {topic}")
    print(f"  Provider: {settings.MODEL_PROVIDER}")
    print(f"  Output  : {settings.OUTPUT_DIR}/")
    print("=" * 64 + "\n")

    try:
        # Import here to avoid importing before logging is configured
        from crew import run_crew

        outputs = run_crew(topic=topic, verbose=not args.quiet)

        print("\n" + "=" * 64)
        print("  ✅  Generation Complete!")
        print("=" * 64)
        print(f"  Elapsed : {outputs['elapsed_seconds']}s")
        print(f"  Outputs saved in: {settings.OUTPUT_DIR}/")
        print("=" * 64 + "\n")

        # Print a preview of the final article
        final = outputs.get("final", "")
        preview = final[:500] + ("…" if len(final) > 500 else "")
        print("📄  Final Article Preview:\n")
        print(preview)

        return 0

    except ValueError as exc:
        logger.error("Configuration error: %s", exc)
        print(f"\n❌  Configuration Error: {exc}")
        print("   Please check your .env file (copy from .env.example).")
        return 1

    except Exception as exc:
        logger.error("Unexpected error: %s", exc, exc_info=True)
        print(f"\n❌  An unexpected error occurred: {exc}")
        print("   Check logs/crew_run.log for details.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
