"""Transport is injected so live and replay runs share one parser."""
from datetime import date
from typing import Protocol


class Collector(Protocol):
    def parse(self, html: str, model: str, url: str, today: date) -> dict: ...


class Transport(Protocol):
    def fetch(self, url: str) -> str: ...
