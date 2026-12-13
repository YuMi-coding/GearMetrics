"""GearMetrics research tools."""
from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("gearmetrics")
except PackageNotFoundError:
    __version__ = "0.9.0"
