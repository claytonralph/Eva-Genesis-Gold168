import sys
sys.dont_write_bytecode = True
def require_python(version):
    if version < (3, 11):
        raise SystemExit('GOLD168 requires Python 3.11 or newer with Tcl/Tk.')
require_python(sys.version_info)
try:
    import tkinter
except ImportError as exc:
    raise SystemExit('GOLD168 requires Tcl/Tk support in the selected Python.') from exc
from app.ui import main
from app.native_check import qualify
if __name__ == '__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--qualification-report':
        raise SystemExit(qualify(sys.argv[2]))
    if len(sys.argv)!=1:
        raise SystemExit('Usage: GOLD168 [--qualification-report NEW-REPORT.json]')
    main()
