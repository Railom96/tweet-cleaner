import json
from datetime import datetime
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ARCHIVE_PATH = PROJECT_ROOT / "data" / "tweets.js"


class ArchiveParserError(Exception):
    """Erro ao ler ou interpretar o arquivo de tweets do X."""


class ArchiveParser:
    """Responsável por ler e normalizar o arquivo tweets.js."""

    def __init__(self, archive_path: Path | str = DEFAULT_ARCHIVE_PATH) -> None:
        self.archive_path = Path(archive_path)

    def load(self) -> list[dict[str, Any]]:
        """
        Lê o arquivo tweets.js e retorna uma lista normalizada de tweets.

        Cada item retornado terá, quando disponível:

        {
            "id": str,
            "text": str,
            "created_at": datetime,
            "favorite_count": int,
            "retweet_count": int,
            "is_reply": bool,
            "is_retweet": bool,
            "raw": dict
        }
        """
        content = self._read_file()
        raw_tweets = self._parse_javascript(content)

        return [
            self._normalize_tweet(item)
            for item in raw_tweets
            if isinstance(item, dict) and isinstance(item.get("tweet"), dict)
        ]

    def _read_file(self) -> str:
        if not self.archive_path.exists():
            raise ArchiveParserError(
                f"Arquivo não encontrado: {self.archive_path}"
            )

        if not self.archive_path.is_file():
            raise ArchiveParserError(
                f"O caminho informado não é um arquivo: {self.archive_path}"
            )

        try:
            content = self.archive_path.read_text(encoding="utf-8-sig")
        except OSError as error:
            raise ArchiveParserError(
                f"Não foi possível ler o arquivo: {error}"
            ) from error

        if not content.strip():
            raise ArchiveParserError(
                f"O arquivo está vazio: {self.archive_path}"
            )

        return content

    @staticmethod
    def _parse_javascript(content: str) -> list[dict[str, Any]]:
        """
        Remove a atribuição JavaScript presente no arquivo do X.

        Exemplo:

        window.YTD.tweets.part0 = [
            ...
        ]
        """
        opening_bracket = content.find("[")

        if opening_bracket == -1:
            raise ArchiveParserError(
                "Não foi possível localizar o início da lista de tweets."
            )

        json_content = content[opening_bracket:].strip()

        # Alguns arquivos podem terminar com ponto e vírgula.
        if json_content.endswith(";"):
            json_content = json_content[:-1].rstrip()

        try:
            parsed_content = json.loads(json_content)
        except json.JSONDecodeError as error:
            raise ArchiveParserError(
                "O arquivo tweets.js não contém um JSON válido. "
                f"Erro na linha {error.lineno}, coluna {error.colno}: "
                f"{error.msg}"
            ) from error

        if not isinstance(parsed_content, list):
            raise ArchiveParserError(
                "O conteúdo do arquivo deveria ser uma lista de tweets."
            )

        return parsed_content

    @staticmethod
    def _normalize_tweet(item: dict[str, Any]) -> dict[str, Any]:
        raw_tweet = item["tweet"]

        text = str(
            raw_tweet.get("full_text")
            or raw_tweet.get("text")
            or ""
        )

        return {
            "id": str(raw_tweet.get("id_str") or raw_tweet.get("id") or ""),
            "text": text,
            "created_at": ArchiveParser._parse_created_at(
                raw_tweet.get("created_at")
            ),
            "favorite_count": ArchiveParser._to_int(
                raw_tweet.get("favorite_count")
            ),
            "retweet_count": ArchiveParser._to_int(
                raw_tweet.get("retweet_count")
            ),
            "is_reply": bool(
                raw_tweet.get("in_reply_to_status_id")
                or raw_tweet.get("in_reply_to_status_id_str")
            ),
            "is_retweet": text.startswith("RT @"),
            "raw": raw_tweet,
        }

    @staticmethod
    def _parse_created_at(value: Any) -> datetime | None:
        if not value:
            return None

        try:
            return datetime.strptime(
                str(value),
                "%a %b %d %H:%M:%S %z %Y",
            )
        except ValueError:
            return None

    @staticmethod
    def _to_int(value: Any) -> int:
        try:
            return int(value)
        except (TypeError, ValueError):
            return 0