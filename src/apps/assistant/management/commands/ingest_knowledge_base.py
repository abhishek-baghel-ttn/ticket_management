"""Ingest synthetic Markdown knowledge into Chroma for RAG."""

from pathlib import Path
from typing import Any

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError, CommandParser

from apps.assistant.rag.store import ingest_knowledge_base


class Command(BaseCommand):
    """Chunk, embed, and index the assessment knowledge pack."""

    help = "Ingest data/support_assistant_rag_knowledge_base into Chroma."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Drop the existing collection before re-indexing.",
        )
        parser.add_argument(
            "--path",
            type=str,
            default="",
            help="Override RAG_KNOWLEDGE_BASE_PATH.",
        )

    def handle(self, *args: Any, **options: Any) -> None:
        kb_path: Path | None = None
        if options["path"]:
            kb_path = Path(options["path"])

        try:
            count = ingest_knowledge_base(
                reset=options["reset"],
                knowledge_base_path=kb_path,
            )
        except FileNotFoundError as exc:
            raise CommandError(str(exc)) from exc
        except ImportError as exc:
            raise CommandError(
                "AI dependencies missing. Run: pip install -r requirements-ai.txt"
            ) from exc

        self.stdout.write(
            self.style.SUCCESS(
                f"Indexed {count} chunks into Chroma at {settings.CHROMA_PATH}"
            )
        )
