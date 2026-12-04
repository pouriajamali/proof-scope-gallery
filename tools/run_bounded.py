# Copyright (c) 2026 Pouria Jamali. SPDX-License-Identifier: MIT
"""Reuse public G2 Job launcher unchanged in a G6-owned copy, never shared writers."""
import argparse, importlib.util, os
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('worker',choices=['check_evidence_profiles.py','evaluate_triage.py']);p.add_argument('output');a=p.parse_args()
    temp=ROOT/'.local/tmp';temp.mkdir(parents=True,exist_ok=True)
    os.environ.update(TEMP=str(temp),TMP=str(temp),PYTHONDONTWRITEBYTECODE='1',DOTNET_CLI_TELEMETRY_OPTOUT='1',DOTNET_NOLOGO='1',DOTNET_CLI_HOME=str(ROOT/'.local/dotnet-home'))
    spec=importlib.util.spec_from_file_location('bounded_job',ROOT/'vendor/g2/tools/run_lab_checks_windows.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    module.ROOT=ROOT
    module.main(a.worker,a.output)
