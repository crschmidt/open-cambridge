"""Paths shared by the handoff tools. Set both before running anything:
   export OC_WORKTREE=/path/to/your/open-cambridge/worktree
   export OC_BATCH=/path/to/a/private/work/folder   (outside the repository)"""
import os, sys
from pathlib import Path
try: W, B = (Path(os.environ[k]).resolve() for k in ('OC_WORKTREE', 'OC_BATCH'))
except KeyError as e: sys.exit(f'Set {e} first. See common.py.')
K = W/'building-models'
SITE = 'https://housing.crschmidt.net'
SETS = {'y2019': ('photos19', 'prop-images'), 'y2021': ('photos21', 'cambma-images-2021')}
