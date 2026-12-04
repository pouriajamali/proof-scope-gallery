# Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
import os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from evaluation.pilot import run
if __name__=='__main__':run(ROOT/'evaluation/frozen-20261204',Path(os.environ['G2_TEST_OUTPUT']),ROOT/'.local/model')
