# Scripts for modeling buildings from saved photos

Helpers for the scripts in `building-models/`. They prepare rows from saved copies of the assessor's photos, without contacting the City's assessor site.

Set these before running anything:

```bash
export OC_WORKTREE=/path/to/your/open-cambridge/worktree
export OC_BATCH=/path/to/a/private/work/folder
export TOOLS=/path/to/this/folder
export PY=/path/to/venv/bin/python
```

`OC_BATCH` holds photos and a property table that includes owner names and sale details. Keep it outside every repository. Never select, print or publish those columns. `PY` needs `building-models/requirements.txt` installed.

| Script | Use |
| --- | --- |
| `prepare.py ROWS.json` | Matches rows to assessor accounts and downloads the photos. `ROWS.json` is a JSON list of row numbers |
| `local_start.py ROW` | Prepares `building-models/work/<row>/`. Replaces `model.py start` |
| `contact.py ROWS.json` | Contact sheets, 12 photos to a page |
| `review.py PREFIX ROW...` | Review sheets for saved rows: photo overlay beside the model |
| `relabel.py ROW...` | Fixes roofs the laser scan labeled as vegetation |

`route-b/` is example code for solving a camera from neighboring houses. It was written for row 252 only and does not run as it is: copy it, replace the measurements, and change `OUT/` to your own folder.
