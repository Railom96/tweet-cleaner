from datetime import datetime
from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.progress import BarColumn, Progress, TextColumn, TimeElapsedColumn
from rich.prompt import Confirm, IntPrompt, Prompt
from rich.table import Table

from tweet_service import TweetService


console = Console()


class Menu:
    def __init__(self) -> None:
        self.service = TweetService()
        self.dry_run = True

    def start(self) -> None:
        user = self.service.get_current_user()

        while True:
            console.clear()
            self.show_header(user)

            option = Prompt.ask(
                "Choose an option",
                choices=["1", "2", "3", "4", "5", "0"],
                default="0",
            )

            if option == "0":
                console.print("\n[bold red]Bye![/bold red]")
                break
            if option == "1":
                self.show_statistics()
            elif option == "2":
                self.show_tweets()
            elif option == "3":
                self.delete_by_date()
            elif option == "4":
                self.delete_older_than_days()
            elif option == "5":
                self.toggle_dry_run()

            input("\nPress ENTER...")

    def show_header(self, user: Any) -> None:
        mode = "[yellow]ON[/yellow]" if self.dry_run else "[bold red]OFF[/bold red]"
        console.print(
            Panel.fit(
                "[bold cyan]Tweet Cleaner[/bold cyan]\n\n"
                "Delete your old tweets safely",
                border_style="cyan",
            )
        )
        console.print(
            f"\n[bold]Logged as:[/bold] {user.name} "
            f"([green]@{user.username}[/green])"
        )
        console.print(f"[bold]Dry Run:[/bold] {mode}\n")
        console.print("[1] Statistics")
        console.print("[2] List Tweets")
        console.print("[3] Delete by Date")
        console.print("[4] Delete older than X days")
        console.print("[5] Toggle Dry Run")
        console.print("[0] Exit\n")

    def show_statistics(self) -> None:
        stats = self.service.get_statistics()
        console.print("\n", Panel.fit("[bold cyan]Tweet Statistics[/bold cyan]", border_style="cyan"))
        console.print(f"\n[bold]Total tweets:[/bold] [green]{stats['total']}[/green]")
        console.print(f"[bold]Original tweets:[/bold] [green]{stats['originals']}[/green]")
        console.print(f"[bold]Replies:[/bold] [green]{stats['replies']}[/green]")
        console.print(f"[bold]Retweets:[/bold] [green]{stats['retweets']}[/green]")
        console.print(f"[bold]Oldest tweet:[/bold] [green]{self.format_date(stats['oldest'])}[/green]")
        console.print(f"[bold]Newest tweet:[/bold] [green]{self.format_date(stats['newest'])}[/green]")

    def show_tweets(self) -> None:
        tweets = self.service.list_tweets()
        console.print("\n", Panel.fit("[bold cyan]Tweets[/bold cyan]", border_style="cyan"))
        self.display_tweets(tweets, "Total displayed")

    def delete_by_date(self) -> None:
        console.print("\n", Panel.fit("[bold cyan]Delete by Date[/bold cyan]", border_style="cyan"))
        date_input = Prompt.ask(
            "\nEnter cutoff date",
            default=datetime.now().strftime("%Y-%m-%d"),
        )

        try:
            cutoff_date = datetime.strptime(date_input, "%Y-%m-%d").date()
        except ValueError:
            console.print("\n[red]Invalid date. Use the format YYYY-MM-DD.[/red]")
            return

        tweets = self.service.find_tweets_before(cutoff_date)
        self.confirm_and_delete(tweets, f"tweets before {date_input}")

    def delete_older_than_days(self) -> None:
        console.print("\n", Panel.fit("[bold cyan]Delete Older Than X Days[/bold cyan]", border_style="cyan"))
        days = IntPrompt.ask("\nEnter the number of days", default=365)

        if days <= 0:
            console.print("\n[red]The number of days must be greater than zero.[/red]")
            return

        tweets = self.service.find_tweets_older_than(days)
        self.confirm_and_delete(tweets, f"tweets older than {days} days")

    def toggle_dry_run(self) -> None:
        if self.dry_run:
            console.print(
                "\n[bold red]Warning:[/bold red] disabling Dry Run enables real deletion "
                "through the X API. This action cannot be undone."
            )
            if not Confirm.ask("Enable real deletion?", default=False):
                console.print("[yellow]Dry Run remains enabled.[/yellow]")
                return

        self.dry_run = not self.dry_run
        status = "enabled" if self.dry_run else "disabled"
        console.print(f"\n[green]Dry Run {status}.[/green]")

    def confirm_and_delete(self, tweets: list[dict[str, Any]], description: str) -> None:
        if not tweets:
            console.print(f"\n[yellow]No {description} were found.[/yellow]")
            return

        console.print(f"\nFound [bold green]{len(tweets)}[/bold green] {description}.")
        self.display_tweets(tweets, "Total selected")

        if self.dry_run:
            if not Confirm.ask("\nRun this selection in Dry Run mode?", default=True):
                console.print("[yellow]Operation cancelled.[/yellow]")
                return
        else:
            console.print(
                "\n[bold red]REAL DELETION ENABLED.[/bold red] "
                "Deleted tweets cannot be restored."
            )
            confirmation = Prompt.ask("Type DELETE to continue", default="CANCEL")
            if confirmation != "DELETE":
                console.print("[yellow]Operation cancelled.[/yellow]")
                return

        with Progress(
            TextColumn("{task.description}"),
            BarColumn(),
            TextColumn("{task.completed}/{task.total}"),
            TimeElapsedColumn(),
            console=console,
        ) as progress:
            task_id = progress.add_task("Processing", total=len(tweets))
            result = self.service.delete_tweets(
                tweets,
                dry_run=self.dry_run,
                on_progress=lambda amount: progress.advance(task_id, amount),
            )

        console.print("\n[bold green]Operation completed.[/bold green]")
        console.print(f"Selected: {result['selected']}")
        console.print(f"Deleted: [green]{result['deleted']}[/green]")
        console.print(f"Skipped: [yellow]{result['skipped']}[/yellow]")
        console.print(f"Errors: [red]{result['errors']}[/red]")
        console.print("See [cyan]logs/delete.log[/cyan] for details.")

    def display_tweets(self, tweets: list[dict[str, Any]], label: str) -> None:
        if not tweets:
            console.print("\n[yellow]No tweets found.[/yellow]")
            return

        console.print("\n", self.create_tweets_table(tweets))
        console.print(f"\n[bold]{label}:[/bold] [green]{len(tweets)}[/green]")

    @staticmethod
    def create_tweets_table(tweets: list[dict[str, Any]]) -> Table:
        table = Table(show_header=True, header_style="bold cyan")
        table.add_column("Date", style="green", no_wrap=True)
        table.add_column("Type", style="yellow", no_wrap=True)
        table.add_column("Tweet")
        table.add_column("Likes", justify="right")
        table.add_column("Retweets", justify="right")

        for tweet in tweets:
            created_at = tweet["created_at"]
            formatted_date = created_at.strftime("%Y-%m-%d") if created_at else "Unknown"
            tweet_type = (
                "Retweet"
                if tweet["is_retweet"]
                else "Reply"
                if tweet["is_reply"]
                else "Original"
            )
            text = str(tweet["text"]).replace("\n", " ").strip()
            if len(text) > 80:
                text = text[:77] + "..."

            table.add_row(
                formatted_date,
                tweet_type,
                text,
                str(tweet["favorite_count"]),
                str(tweet["retweet_count"]),
            )

        return table

    @staticmethod
    def format_date(value: Any) -> str:
        return value.strftime("%Y-%m-%d %H:%M") if value else "Unknown"
