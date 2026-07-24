from rich.console import Console

from cli.menu import Menu
from config import ConfigurationError
from parsers.archive_parser import ArchiveParserError
from twitter_client import TwitterClientError


console = Console()


def main() -> None:
    try:
        Menu().start()
    except (ConfigurationError, ArchiveParserError, TwitterClientError) as error:
        console.print(f"[bold red]Error:[/bold red] {error}")
    except KeyboardInterrupt:
        console.print("\n[yellow]Operation cancelled by user.[/yellow]")


if __name__ == "__main__":
    main()
