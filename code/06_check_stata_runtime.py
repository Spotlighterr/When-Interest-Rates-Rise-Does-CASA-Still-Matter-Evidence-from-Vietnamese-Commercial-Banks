"""Verify the actual Stata 17 executable, exit code and batch log.

Uses StataCorp's Windows /e do batch route, with a hidden process window.
Does not print license information. Never treats version 17 emulation as proof.
"""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import json
import os
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--stata', type=Path, help='Path to the installed Stata 17 executable')
    args = parser.parse_args()
    candidates = [args.stata] if args.stata else []
    names = ['StataMP-64.exe', 'StataSE-64.exe', 'Stata-64.exe', 'StataMP.exe', 'StataSE.exe', 'Stata.exe']
    if not args.stata:
        for name in names:
            resolved = shutil.which(name)
            if resolved:
                candidates.append(Path(resolved))
        for base in [os.environ.get('ProgramFiles', 'C:/Program Files'),
                     os.environ.get('ProgramFiles(x86)', 'C:/Program Files (x86)'),
                     'C:/Stata17', 'D:/Stata17']:
            folder = Path(base)
            if folder.name != 'Stata17':
                folder = folder / 'Stata17'
            candidates.extend(folder / name for name in names)
    executable = next((p.resolve() for p in candidates if p and p.is_file()), None)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    run_dir = ROOT / 'logs' / ('stata_runtime_' + stamp)
    run_dir.mkdir(parents=True)
    result = dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),
                  executable=str(executable) if executable else None,
                  status='NOT_FOUND', stata_ran=False, real_stata17_verified=False)
    if executable:
        command = [str(executable), '/e', 'do', str(ROOT / 'code/00_verify_stata17_runtime.do')]
        result['command'] = command
        try:
            process = subprocess.run(command, cwd=run_dir, capture_output=True, timeout=120,
                                     creationflags=subprocess.CREATE_NO_WINDOW)
            result['stata_ran'] = True
            result['process_exit_code'] = process.returncode
            log = run_dir / '00_verify_stata17_runtime.log'
            result['log_exists'] = log.exists()
            text = log.read_text(encoding='utf-8', errors='replace') if log.exists() else ''
            # Batch startup may echo license ownership/serial metadata. Keep it
            # out of the replication repository without hiding command errors.
            sanitized = re.sub(r'(?im)^.*(?:Serial number:|Licensed to:|License number:|License key:).*$\n?',
                               '[License metadata redacted]\n', text)
            if log.exists() and sanitized != text:
                log.write_text(sanitized, encoding='utf-8')
                result['license_metadata_redacted'] = True
            text = sanitized
            result['completion_marker'] = any(line.strip() == 'CASA_STATA17_RUNTIME_OK'
                                              for line in text.splitlines())
            result['stata_error_codes'] = [int(x) for x in re.findall(r'^r\((\d+)\);?\s*$', text, re.M)]
            result['real_stata17_verified'] = bool(process.returncode == 0
                                                    and result['completion_marker']
                                                    and not result['stata_error_codes'])
            result['status'] = 'VERIFIED' if result['real_stata17_verified'] else 'EXECUTION_OR_LOG_CHECK_FAILED'
        except (OSError, subprocess.TimeoutExpired) as error:
            result.update(status='LAUNCH_FAILED_OR_TIMED_OUT', error_type=type(error).__name__)
    (run_dir / 'runtime_check.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))
    return 0 if result['real_stata17_verified'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
