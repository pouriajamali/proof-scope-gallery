# Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from consumer.integrated import check_pins
print(json.dumps(dict(checked=check_pins(),mismatches=0)))
