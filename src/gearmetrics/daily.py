"""One Hub refresh for a persistent local workspace, suitable for a timer."""
import argparse
import shutil
from datetime import datetime, timezone
from pathlib import Path

from .analysis import panel
from .collectors.hub import HubCollector
from .collectors.runner import Live, exclusive, refresh
from .repository import BUNDLED, read, workspace, write
from .validation import validate


def run(root, factory=Live, models=None):
    root = root.resolve()
    root.mkdir(parents=True, exist_ok=True)
    with exclusive(root), workspace(root, custom=True) as ws:
        if not ws.data.exists():
            shutil.copytree(BUNDLED, ws.data)
        validate()
        targets = list(dict.fromkeys(r['model'] for r in read('hub')
                                    if r['model'] != 'Nikon Z5 II'))
        if models:
            unknown = set(models).difference(targets)
            if unknown:
                raise ValueError(f"Unsupported models: {sorted(unknown)}")
            targets = [m for m in targets if m in models]
        log = []
        source = None
        stopped = False
        for model in targets:
            state, detail = 'skipped', 'source unavailable'
            if not stopped:
                try:
                    if source is None:
                        source = factory()
                    count = refresh(HubCollector(), source, datetime.now(timezone.utc).date(),
                                    model, commit=True)
                    state, detail = ('added' if count else 'duplicate'), ''
                except (OSError, ValueError, ArithmeticError) as exc:
                    state, detail = 'error', str(exc)
                    stopped = (source is None or getattr(exc, 'code', None) in (403, 429)
                               or detail == 'robots exclusion')
            stamp = datetime.now(timezone.utc)
            log.append(dict(checked_utc=stamp.isoformat(), model=model, status=state, detail=detail))
            print(model, state, detail, flush=True)
        write(root / 'logs' / (stamp.strftime('%Y%m%dT%H%M%S%fZ') + '.csv'), log)
        validate()
        panel.run()
        return int(any(r['status'] in ('error', 'skipped') for r in log))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('workspace', type=Path)
    cli.add_argument('--model', action='append')
    args = cli.parse_args()
    raise SystemExit(run(args.workspace, models=args.model))
