"""Execute R with real return-code and dated stdout/stderr/session evidence."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import json
import os
import shutil
import subprocess
import winreg

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--rscript')
    parser.add_argument('script')
    parser.add_argument('arguments',nargs='*')
    args=parser.parse_args()
    runtime=args.rscript or shutil.which('Rscript')
    if not runtime:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\R-core\R') as key:
            install=winreg.QueryValueEx(key,'InstallPath')[0]
        runtime=str(Path(install)/'bin/Rscript.exe')
    if not Path(runtime).is_file():
        raise FileNotFoundError('Rscript runtime unavailable')
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    stem=ROOT/'logs'/f'R_{Path(args.script).stem}_{stamp}'
    env=dict(os.environ,LC_ALL='C')
    command=[runtime,args.script,*args.arguments]
    start=datetime.now(timezone.utc).isoformat()
    result=subprocess.run(command,cwd=ROOT,env=env,capture_output=True)
    Path(str(stem)+'.stdout.log').write_bytes(result.stdout)
    Path(str(stem)+'.stderr.log').write_bytes(result.stderr)
    summary=dict(started_at_utc=start,finished_at_utc=datetime.now(timezone.utc).isoformat(),
                 command=command,returncode=result.returncode,
                 stdout_log=Path(str(stem)+'.stdout.log').relative_to(ROOT).as_posix(),
                 stderr_log=Path(str(stem)+'.stderr.log').relative_to(ROOT).as_posix())
    Path(str(stem)+'.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(result.stdout.decode('utf-8',errors='replace'))
    print(result.stderr.decode('utf-8',errors='replace'))
    print(json.dumps(summary,indent=2))
    return result.returncode


if __name__=='__main__':
    raise SystemExit(main())
