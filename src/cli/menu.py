from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

from tweet_service import TweetService


console = Console()


class Menu:

    def __init__(self):
        self.service = TweetService()

    def start(self):
        user = self.service.get_current_user()

        while True:
            console.clear()

            console.print(
                Panel.fit(
                    "[bold cyan]Tweet Cleaner[/bold cyan]\n\n"
                    "Delete your old tweets safely",
                    border_style="cyan"
                )
            )

            console.print()

            console.print(
                f"[bold]Logged as:[/bold] "
                f"{user.name} "
                f"([green]@{user.username}[/green])"
            )

            console.print()

            console.print("[1] Statistics")
            console.print("[2] List Tweets")
            console.print("[3] Delete by Date")
            console.print("[4] Delete older than X days")
            console.print("[5] Dry Run")
            console.print("[0] Exit")

            console.print()

            option = Prompt.ask(
                "Choose an option",
                choices=["1", "2", "3", "4", "5", "0"],
                default="0"
            )

            if option == "0":
                console.print()
                console.print("[bold red]Bye![/bold red]")
                break

            if option == "1":
                self.show_statistics()

            elif option == "2":
                self.show_tweets()

            else:
                console.print()
                console.print("[yellow]Feature under development[/yellow]")

            input("\nPress ENTER...")

    def show_statistics(self):
        stats = self.service.get_statistics()

        oldest = self.format_date(stats["oldest"])
        newest = self.format_date(stats["newest"])

        console.print()
        console.print(
            Panel.fit(
                "[bold cyan]Tweet Statistics[/bold cyan]",
                border_style="cyan"
            )
        )

        console.print()
        console.print(
            f"[bold]Total tweets:[/bold] "
            f"[green]{stats['total']}[/green]"
        )
        console.print(
            f"[bold]Original tweets:[/bold] "
            f"[green]{stats['originals']}[/green]"
        )
        console.print(
            f"[bold]Replies:[/bold] "
            f"[green]{stats['replies']}[/green]"
        )
        console.print(
            f"[bold]Retweets:[/bold] "
            f"[green]{stats['retweets']}[/green]"
        )
        console.print(
            f"[bold]Oldest tweet:[/bold] "
            f"[green]{oldest}[/green]"
        )
        console.print(
            f"[bold]Newest tweet:[/bold] "
            f"[green]{newest}[/green]"
        )

    def show_tweets(self):
        tweets = self.service.list_tweets()

        console.print()
        console.print(
            Panel.fit(
                "[bold cyan]Tweets[/bold cyan]",
                border_style="cyan"
            )
        )

        if not tweets:
            console.print()
            console.print("[yellow]No tweets found.[/yellow]")
            return

        table = Table(show_header=True, header_style="bold cyan")

        table.add_column("Date", style="green", no_wrap=True)
        table.add_column("Type", style="yellow", no_wrap=True)
        table.add_column("Tweet")
        table.add_column("Likes", justify="right")
        table.add_column("Retweets", justify="right")

        for tweet in tweets:
            created_at = tweet["created_at"]

            date = (
                created_at.strftime("%Y-%m-%d")
                if created_at is not None
                else "Unknown"
            )

            if tweet["is_retweet"]:
                tweet_type = "Retweet"
            elif tweet["is_reply"]:
                tweet_type = "Reply"
            else:
                tweet_type = "Original"

            text = tweet["text"].replace("\n", " ").strip()

            if len(text) > 80:
                text = text[:77] + "..."

            table.add_row(
                date,
                tweet_type,
                text,
                str(tweet["favorite_count"]),
                str(tweet["retweet_count"]),
            )

        console.print()
        console.print(table)
        console.print()
        console.print(
            f"[bold]Total displayed:[/bold] "
            f"[green]{len(tweets)}[/green]"
        )

    @staticmethod
    def format_date(value):
        if value is None:
            return "Unknown"

        return value.strftime("%Y-%m-%d %H:%M")