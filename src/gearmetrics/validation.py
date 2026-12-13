"""Validate the research snapshot before fitting or refreshing."""
from datetime import date
from math import isfinite
from .repository import BUNDLED, current, load, read


def positive(value):
    return isfinite(float(value)) and float(value) > 0


def validate():
    keys = {"cpi": ("month",), "events": ("row_id",), "prices": ("model", "retrieved"),
            "sold30": ("model", "update_utc"), "buffer": ("model", "card", "gb", "mode"),
            "cards": ("card",), "hub": ("model", "asof"), "conflicts": ("model", "asof"),
            "updates": ("model", "asof")}
    tables = {}
    files = sorted(BUNDLED.glob("*.csv"))
    if (current().data / "updates.csv").exists():
        files.append(current().data / "updates.csv")
    for path in files:
        name = path.stem
        rows = read(name)
        schema = list(load(BUNDLED / ("hub.csv" if name == "updates" else path.name))[0])
        if list(rows[0]) != schema:
            raise ValueError(f"{name}: invalid column names or order")
        seen = set()
        for line, row in enumerate(rows, 2):
            try:
                key = tuple(row[k].strip() for k in keys.get(name, ("model",)))
                if not all(key) or key in seen:
                    raise ValueError(f"empty or duplicate key {key}")
                seen.add(key)
                for field in ("usd", "cpi", "msrp", "msrp_usd", "ask", "median_usd", "n"):
                    if field in row:
                        if not row[field] and ((name == "candidates" and row["method"].startswith("no_"))
                                               or name == "market"):
                            continue
                        if not positive(row[field]):
                            raise ValueError(f"invalid {field}")
                for field in ("announced", "month", "retrieved", "asof", "sold_date", "update_utc"):
                    if field in row and (row[field] or name != "market"):
                        date.fromisoformat(row[field] + ("-01" if field in ("announced","month") else ""))
                if "window_days" in row:
                    if row["window_days"] not in ("30", "90") or int(row["n"]) < 8:
                        raise ValueError("invalid sales window or count")
                    for k in ("change30_pct", "change90_pct"):
                        if not isfinite(float(row[k])) or float(row[k]) <= -100:
                            raise ValueError(f"invalid {k}")
            except ValueError as error:
                raise ValueError(f"{path.name}:{line}: {error}") from error
        tables[name] = rows
    models = {r["model"] for r in tables["cameras"]}
    if {r["model"] for r in tables["prices"]} != models:
        raise ValueError("Sony catalog and quote models differ")
    months = {r["month"] for r in tables["cpi"]}
    for name in ("cameras","expansion","candidates","market"):
        for r in tables[name]:
            if r["announced"] and r["announced"] not in months:
                raise ValueError(f"Missing CPI for {r['model']}")
    hub = {(r["model"], r["asof"]) for r in tables["hub"]}
    urls = {r["model"]:r["url"] for r in tables["hub"]}
    for r in tables.get("updates", []):
        if (r["model"], r["asof"]) in hub or urls.get(r["model"]) != r["url"]:
            raise ValueError("Conflicting or unknown Hub observation")
    return len(tables)
