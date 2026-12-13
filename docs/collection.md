# Daily camera prices

The pilot uses the Used Camera Hub market price for 26 bodies. The adapter
reads public English pages with a delay and checks robots instructions.
Use it only where permitted. Check the [method](https://usedcamerahub.com/methodology)
and source terms before scheduling. The median can include dealer inventory
removals and eBay sales. The published window can change from 30 to 90 days.
No raw transactions are retrieved. MPB, CPI and eBay input tables stay frozen.

## Run once

Use Python 3.12 from the project root. No dependency installation is required.
The private pilot workspace is created under runs/live and ignored by git.
Keep it on persistent storage and back it up before replacing the project.

```sh
PYTHONPATH=src python3.12 -m gearmetrics.daily runs/live --model "Canon EOS R6 Mark II"
PYTHONPATH=src python3.12 -m gearmetrics.daily runs/live
```

Choose one command. Omitting the model checks all supported bodies.
The job initializes a missing workspace, checks each model separately,
then rebuilds the panel. Each model commits independently. A same-day
revision is flagged as a conflict and the first value is preserved. A 403,
429 or robots exclusion stops subsequent requests. Check logs after nonzero
exit. Avoid concurrent manual runs. If a forced termination leaves a lock in
the workspace or data directory, verify no writer is active before clearing it.

| Relative to runs/live | Contents |
|---|---|
| data/updates.csv | New observations with source dates, counts, window and URL |
| results/observed_panel.csv | Frozen plus new observations, including the frozen audit-only Nikon Z5 II |
| results/latest_trends.csv | Includes back-calculated rows marked inferred |
| logs/*.csv | Per-model UTC checks from the daily job |

The source prints month and day. The parser infers year from UTC. A date may
be one day ahead of US Central local time. A duplicate date adds no row.
Missing observations are not zero prices.

## Optional Linux user timer

Place the project at ~/gearmetrics. Check that python3.12 is on the user
service PATH. Review ops/gearmetrics.service before enabling. The example runs
at 06:17 machine local time with catch-up after missed runs. The user service
manager must be active. For a NAS container, use its scheduler with the same
Python command and mount runs/live on a persistent volume. Do not run both.

```sh
mkdir -p ~/.config/systemd/user
cp ops/gearmetrics.service ops/gearmetrics.timer ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now gearmetrics.timer
systemctl --user list-timers gearmetrics.timer
journalctl --user -u gearmetrics.service -n 50
```

Stop future runs with `systemctl --user disable --now gearmetrics.timer`.
Cloning this repository does not install a job. No remote data push occurs.
