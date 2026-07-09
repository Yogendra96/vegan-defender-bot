#!/usr/bin/env python3
import sys
from pathlib import Path

import dotenv
from rich.console import Console

dotenv.load_dotenv(Path(__file__).parent / ".env")

from src.approve import cli as approve_cli  # noqa: E402
from src.config import config  # noqa: E402
from src.db import ReplyDatabase  # noqa: E402
from src.monitor import scan_and_queue  # noqa: E402
from src.poster import post_approved_replies  # noqa: E402

console = Console()


def cmd_scan():
    console.print("[blue]Scanning X for attack tweets...[/blue]")
    count = scan_and_queue()
    console.print(f"[green]Queued {count} new candidates.[/green]")


def cmd_post():
    console.print("[blue]Posting approved replies...[/blue]")
    count = post_approved_replies()
    console.print(f"[green]Posted {count} replies.[/green]")


def cmd_queue():
    db = ReplyDatabase(config.REPLY_DB_PATH)
    items = db.get_pending_queue()
    if not items:
        console.print("[yellow]Queue is empty.[/yellow]")
        return
    for item in items:
        console.print(
            f"  [#{item['id']}] {item['author_handle']}: "
            f"{item['tweet_text'][:50]}... "
            f"→ {item['response_text'][:50]}... "
            f"({item['confidence']:.2f})"
        )
    console.print(f"\nTotal: {len(items)} pending")


def main():
    if len(sys.argv) < 2:
        console.print("[red]Usage:[/red]")
        console.print("  uv run python run.py scan")
        console.print("  uv run python run.py post")
        console.print("  uv run python run.py queue")
        console.print("  uv run python run.py approve [args]")
        sys.exit(1)

    cmd = sys.argv[1]
    if cmd == "scan":
        cmd_scan()
    elif cmd == "post":
        cmd_post()
    elif cmd == "queue":
        cmd_queue()
    elif cmd == "approve":
        sys.argv = ["approve"] + sys.argv[2:]
        approve_cli()
    else:
        console.print(f"[red]Unknown command: {cmd}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()
