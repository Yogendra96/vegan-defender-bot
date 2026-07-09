import sys

from rich.console import Console
from rich.table import Table

from src.config import config
from src.db import ReplyDatabase
from src.poster import post_reply

console = Console()


def _build_table(items: list[dict]) -> Table:
    table = Table(title="Vegan Defender Bot — Approval Queue")
    table.add_column("ID", style="cyan")
    table.add_column("Author", style="magenta")
    table.add_column("Attack", style="red", no_wrap=False)
    table.add_column("Response", style="green", no_wrap=False)
    table.add_column("Type", style="yellow")
    table.add_column("Confidence", style="blue")

    for item in items:
        table.add_row(
            str(item["id"]),
            item.get("author_handle", "?")[:15],
            item["tweet_text"][:60] + "...",
            item["response_text"][:60] + "...",
            item["response_type"],
            f"{item['confidence']:.2f}",
        )
    return table


def list_queue():
    db = ReplyDatabase(config.REPLY_DB_PATH)
    items = db.get_pending_queue()
    if not items:
        console.print("[yellow]Queue is empty.[/yellow]")
        return
    console.print(_build_table(items))
    console.print(f"\nTotal pending: {len(items)}")


def approve_by_id(queue_id: int):
    db = ReplyDatabase(config.REPLY_DB_PATH)
    result = db.approve_reply(queue_id)
    if result is None:
        console.print(f"[red]Queue item {queue_id} not found.[/red]")
        return

    success = post_reply(result["tweet_id"], result["response_text"])
    status = "posted" if success else "failed"
    db.mark_posted(result["reply_id"], status)
    if success:
        console.print(f"[green]✓ Reply posted to tweet {result['tweet_id']}[/green]")
    else:
        console.print(
            f"[red]✗ Failed to post reply for tweet {result['tweet_id']}[/red]"
        )


def reject_by_id(queue_id: int):
    db = ReplyDatabase(config.REPLY_DB_PATH)
    db.reject_reply(queue_id)
    console.print(f"[yellow]Rejected queue item {queue_id}[/yellow]")


def approve_all(confirm: bool = True):
    db = ReplyDatabase(config.REPLY_DB_PATH)
    items = db.get_pending_queue()
    if not items:
        console.print("[yellow]Queue is empty.[/yellow]")
        return

    if confirm:
        console.print(f"Approve all {len(items)} pending items?")
        response = input("Type 'yes' to confirm: ")
        if response.lower() != "yes":
            console.print("[yellow]Cancelled.[/yellow]")
            return

    for item in items:
        result = db.approve_reply(item["id"])
        if result is None:
            continue
        success = post_reply(result["tweet_id"], result["response_text"])
        status = "posted" if success else "failed"
        db.mark_posted(result["reply_id"], status)

    console.print(f"[green]✓ Processed {len(items)} items[/green]")


def cli():
    if len(sys.argv) < 2:
        list_queue()
        return

    cmd = sys.argv[1]
    if cmd == "list":
        list_queue()
    elif cmd == "approve" and len(sys.argv) >= 3:
        if sys.argv[2] == "--all":
            approve_all()
        else:
            approve_by_id(int(sys.argv[2]))
    elif cmd == "reject" and len(sys.argv) >= 3:
        reject_by_id(int(sys.argv[2]))
    else:
        console.print("[red]Usage:[/red]")
        console.print("  uv run python -m src.approve")
        console.print("  uv run python -m src.approve list")
        console.print("  uv run python -m src.approve approve <id>")
        console.print("  uv run python -m src.approve approve --all")
        console.print("  uv run python -m src.approve reject <id>")


if __name__ == "__main__":
    cli()
