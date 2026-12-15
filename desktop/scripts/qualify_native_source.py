"""Run all source qualification suites on a native graphical host, with separate logs."""
import argparse
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.output_paths import new_output_dir
from scripts.verify_package import verify


def suite_commands(root, output):
    gui = sorted(p.stem for p in (root / 'tests').glob('gui_*.py') if p.is_file())
    if not gui or 'gui_smoke' not in gui or 'gui_review_followup' not in gui:
        raise ValueError('Required GUI suites missing')
    commands = [('unit', ['-m', 'unittest', 'discover', '-s', 'tests', '-v'])]
    for name in gui:
        args = ['-m', 'tests.' + name]
        if name == 'gui_smoke':
            args.extend(['--output', str(output / 'source-gui-smoke')])
        commands.append((name, args))
    return commands


def run(output):
    before = verify(ROOT)
    output = new_output_dir(output, ROOT)
    record = {'schema': 'gold168.native-source-qualification.v1', 'status': 'FAIL',
              'platform': platform.platform(), 'python': sys.version, 'suites': []}
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    try:
        for name, args in suite_commands(ROOT, output):
            print('RUN', name, flush=True)
            start = time.monotonic()
            entry = {'name': name, 'status': 'FAIL', 'log': name + '.log'}
            record['suites'].append(entry)
            with (output / entry['log']).open('xb') as log:
                result = subprocess.run([sys.executable, '-B', *args], cwd=ROOT,
                                        env=env, stdout=log, stderr=subprocess.STDOUT,
                                        timeout=300, check=False)
            entry.update(exit_code=result.returncode, seconds=round(time.monotonic()-start, 3))
            if result.returncode != 0:
                raise RuntimeError(f'{name} failed; see {output / entry["log"]}')
            entry['status'] = 'PASS'
            print('PASS', name, flush=True)
        if verify(ROOT) != before:
            raise ValueError('Source changed during qualification')
        record['status'] = 'PASS'
    except Exception as exc:
        record['error'] = f'{type(exc).__name__}: {exc}'
        raise
    finally:
        (output / 'source-suite-report.json').write_text(json.dumps(record, indent=2)+'\n', encoding='utf-8')
    return record


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    run(parser.parse_args().output)
