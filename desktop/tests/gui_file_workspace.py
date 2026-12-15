import tempfile,time,tkinter as tk
from pathlib import Path
from app.model import Lab,verify_handover
from app.ui import App
from tests.gui_regression import check
from tests.gui_polish import visible

def main(output=None):
    before=verify_handover()
    with tempfile.TemporaryDirectory() as d:
        d=Path(d); root=tk.Tk(); app=App(root,Lab(),d/'prefs'); root.update()
        def wait():
            deadline=time.monotonic()+30
            while app.busy and time.monotonic()<deadline:root.update();time.sleep(.01)
            check(not app.busy,'worker completes')
        try:
            app.show('Files');root.update();check(app.nav['Files'].cget('image')!='','file navigation icon')
            p=d/'input';p.write_bytes(b'GOLD168 GUI file test'*10000); q=d/'encrypted.g168';r=d/'restored'; pw='test password 12345'
            app.file_src.set(str(p));app.file_dst.set(str(q));app.file_password.set(pw);app.file_confirm.set(pw);app.file_start.invoke();wait()
            check(q.is_file() and q.read_bytes()!=p.read_bytes(),'GUI encryption produces container')
            check(app.file_password.get()=='' and app.file_confirm.get()=='','password fields cleared')
            app.file_mode.set('Decrypt');app.file_controls[0].event_generate('<<ComboboxSelected>>');root.update()
            check('disabled' in app.file_controls[-2].state() and 'disabled' in app.file_controls[-1].state() and app.file_dst.get()=='' and app.file_confirm.get()=='','decrypt mode selection clears fields and disables controls')
            app.file_src.set(str(q));app.file_dst.set(str(r));app.file_password.set(pw);app.file_start.invoke();wait()
            check(r.read_bytes()==p.read_bytes(),'GUI decryption restores exact bytes')
            check(float(app.file_progress['value'])==100,'completed progress')
            app.file_dst.set(str(d/'wrong'));app.file_password.set('wrong');app.file_start.invoke();wait();check('Authentication failed' in app.file_status.cget('text') and not (d/'wrong').exists(),'GUI authentication failure')
            check('disabled' in app.file_controls[-2].state() and 'disabled' in app.file_controls[-1].state(),'decrypt controls remain disabled after worker')
            app.file_mode.set('Encrypt');app.file_controls[0].event_generate('<<ComboboxSelected>>');root.update()
            check('disabled' not in app.file_controls[-2].state() and 'readonly' in app.file_controls[-1].state() and 'disabled' not in app.file_controls[-1].state(),'encrypt mode restores confirm and readonly profile')
            root.geometry('900x600');app.scale.set('Large');app.apply_scale();app.show('Files');root.update();check(visible(app.file_start,root) and visible(app.file_stop,root),'compact action visibility');check(visible(app.nav['About'],root),'all navigation visible')
            if output:
                from PIL import ImageGrab
                root.geometry('1160x790');app.scale.set('Standard');app.apply_scale();app.show('Files');root.update();x,y=root.winfo_rootx(),root.winfo_rooty();ImageGrab.grab(bbox=(x,y,x+root.winfo_width(),y+root.winfo_height())).save(output)
        finally:root.destroy()
    check(before==verify_handover(),'frozen reference unchanged')
if __name__=='__main__':
    import sys
    main(sys.argv[1] if len(sys.argv)>1 else None)
