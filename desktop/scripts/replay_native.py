"""Run the unchanged historical fixed-fixture qualifier in a disposable copy."""
import argparse, hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile
sys.dont_write_bytecode=True
ROOT=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
from app.model import HANDOVER, verify_handover
from app.output_paths import new_output_dir

def replay(output):
    before=verify_handover()
    output=new_output_dir(output,ROOT)
    report={'status':'FAIL','scope':'historical fixed synthetic reference replay','comparisons':{}}
    try:
        with tempfile.TemporaryDirectory(prefix='gold168-native-') as tmp:
            work=pathlib.Path(tmp)
            shutil.copytree(HANDOVER/'reference',work/'reference')
            env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'); env.pop('PYTHONOPTIMIZE',None)
            with (output/'native-replay.log').open('w',encoding='utf-8') as log:
                result=subprocess.run([sys.executable,'-B','reference/qualify.py'],cwd=work,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=300)
            report['exit_code']=result.returncode
            if result.returncode: raise RuntimeError('Historical qualifier failed; see log')
            for name in ('gold168_kats.json','qualification.json'):
                generated=(work/'evidence'/name).read_bytes()
                frozen=(HANDOVER/'evidence/foundation'/name).read_bytes()
                (output/name).write_bytes(generated)
                report['comparisons'][name]={'byte_identical':generated==frozen,'sha256':hashlib.sha256(generated).hexdigest()}
                if generated!=frozen: raise ValueError('Generated evidence differs: '+name)
        report['status']='PASS'
    except Exception as exc:
        report['error']=f'{type(exc).__name__}: {exc}'
    finally:
        try: report['frozen_unchanged']=verify_handover()==before
        except Exception as exc: report['frozen_unchanged']=False; report['integrity_error']=str(exc)
        if not report['frozen_unchanged']: report['status']='FAIL'
        (output/'replay-report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))
    return 0 if report['status']=='PASS' else 1
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('output',type=pathlib.Path)
    raise SystemExit(replay(parser.parse_args().output))
