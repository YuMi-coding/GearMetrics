"""Stage a complete refresh before appending any observations."""
import time
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.robotparser import RobotFileParser

from gearmetrics.repository import BUNDLED, current, read, write
from gearmetrics.validation import validate
from .base import Collector, Transport
from .hub import status

AGENT = "GearMetrics"
HOST = "usedcamerahub.com"


class Replay:
    def __init__(self, directory: Path):
        self.directory = directory

    def fetch(self, url: str) -> str:
        slug = urlparse(url).path.rstrip("/").split("/")[-1]
        return (self.directory / f"{slug}.html").read_text(encoding="utf-8")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class Live:
    def __init__(self):
        self.policy = RobotFileParser()
        self.policy.parse(self._get(f"https://{HOST}/robots.txt").splitlines())

    def _get(self, url):
        target = urlparse(url)
        if target.scheme != "https" or target.netloc != HOST:
            raise ValueError("unexpected source")
        request = Request(url, headers={"User-Agent": AGENT})
        with build_opener(NoRedirect()).open(request, timeout=20) as response:
            return response.read(3_000_000).decode("utf-8")

    def fetch(self, url):
        if not self.policy.can_fetch(AGENT, url):
            raise ValueError("robots exclusion")
        time.sleep(max(3, self.policy.crawl_delay(AGENT) or 0))
        return self._get(url)


@contextmanager
def exclusive(folder):
    lock = folder / ".collect.lock"
    try:
        lock.touch(exist_ok=False)
    except FileExistsError:
        raise ValueError("another writer holds .collect.lock") from None
    try:
        yield
    finally:
        lock.unlink(missing_ok=True)


def refresh(collector: Collector, transport: Transport, today: date,
            model: str | None = None, commit: bool = False) -> int:
    folder = current().data
    if commit and folder.resolve() == BUNDLED:
        raise ValueError("run gearmetrics init in a writable workspace first")
    validate()
    frozen = read("hub")
    targets = {r["model"]:r["url"] for r in frozen if r["model"] != "Nikon Z5 II"}
    if model is not None:
        if model not in targets:
            raise ValueError(f"unknown or unsupported model: {model}")
        targets = {model:targets[model]}
    path = folder / "updates.csv"
    incoming = []
    for name, url in targets.items():
        incoming.append(collector.parse(transport.fetch(url), name, url, today))

    def merge():
        previous = read("updates") if path.exists() else []
        new = []
        for row in incoming:
            outcome = status(row, frozen + previous + new)
            if outcome == "conflict":
                raise ValueError(f"conflicting quote: {row['model']} {row['asof']}")
            if outcome == "new":
                new.append(row)
        if commit and new:
            write(path, previous + new)
        return len(new)

    if commit:
        with exclusive(folder):
            return merge()
    return merge()
