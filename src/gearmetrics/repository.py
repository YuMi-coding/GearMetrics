"""Workspace isolation and atomic, UTF-8 CSV storage."""
import csv
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile

BUNDLED = Path(__file__).resolve().parent / "data"


@dataclass(frozen=True)
class Workspace:
    data: Path
    output: Path


_active = ContextVar("workspace", default=Workspace(BUNDLED, Path("results")))


def current() -> Workspace:
    return _active.get()


@contextmanager
def workspace(root: Path, custom: bool = False):
    root = root.resolve()
    data = root / "data" if custom else BUNDLED
    output = root / "results"
    if output.resolve().is_relative_to(BUNDLED) or output.resolve() == data.resolve():
        raise ValueError("Results must be separate from source data")
    token = _active.set(Workspace(data, output))
    try:
        yield current()
    finally:
        _active.reset(token)


def load(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError(f"{path.name}: missing or duplicate headers")
        rows = list(reader)
        if not rows or any(None in row or None in row.values() for row in rows):
            raise ValueError(f"{path.name}: empty or malformed CSV")
        return rows


def read(name):
    return load(current().data / f"{name}.csv")


def write(path: Path, rows):
    if path.resolve().is_relative_to(BUNDLED):
        raise ValueError("Bundled data is read-only")
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", encoding="utf8", newline="", dir=path.parent,
                            delete=False) as stream:
        temp = Path(stream.name)
        try:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            for row in rows:
                writer.writerow({k: round(v, 7) if isinstance(v, float) else v
                                 for k, v in row.items()})
            stream.flush()
        except BaseException:
            stream.close()
            temp.unlink(missing_ok=True)
            raise
    try:
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def save(name, rows):
    write(current().output / f"{name}.csv", rows)
