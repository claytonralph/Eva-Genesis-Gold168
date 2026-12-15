"""Private Windows test installer. Installs the unchanged GOLD168 source application."""
import os, sys, pathlib, zipfile, stat, subprocess, shutil, threading, queue, traceback, hashlib
import tkinter as tk
from tkinter import ttk, messagebox
P=pathlib.Path
BASE=P(__file__).resolve().parent
TARGET=P(os.environ['LOCALAPPDATA'])/'Programs'/'VTM Labs'/'GOLD168-1.0-Test'
LOG=P(os.environ['LOCALAPPDATA'])/'GOLD168-1.0-Setup.log'
ENV={k:v for k,v in os.environ.items() if not k.upper().startswith(('PYTHON','PIP_'))}
ENV.update(PYTHONDONTWRITEBYTECODE='1',PYTHONNOUSERSITE='1')
CHECK="import tkinter, cryptography; from cryptography.hazmat.primitives.ciphers.aead import AESGCM; from importlib.metadata import version; assert cryptography.__version__ == version('cryptography') == '46.0.4'"
FLAGS=0x08000000 if os.name=='nt' else 0

def run(args, log, cwd=None, check=True):
    return subprocess.run([str(x) for x in args], cwd=cwd, env=ENV, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, check=check, creationflags=FLAGS, timeout=600).returncode

def unpack(archive, dest):
    prefix='GOLD168-1.0-PROTOTYPE/'
    seen=set()
    with zipfile.ZipFile(archive) as z:
        for item in z.infolist():
            name=item.filename
            if not name.startswith(prefix): raise ValueError('Unexpected archive root')
            rel=name[len(prefix):].rstrip('/')
            if not rel and item.is_dir(): continue
            parts=rel.split('/')
            if any(not p or p in ('.','..') or ':' in p or '\\' in p or p.endswith(('.', ' ')) for p in parts): raise ValueError('Invalid archive path')
            key=rel.casefold()
            if key in seen: raise ValueError('Duplicate archive entry')
            seen.add(key)
            if stat.S_ISLNK(item.external_attr >> 16): raise ValueError('Archive link forbidden')
            p=dest.joinpath(*parts)
            if item.is_dir(): p.mkdir(parents=True,exist_ok=True)
            else:
                p.parent.mkdir(parents=True,exist_ok=True)
                with z.open(item) as a,p.open('xb') as b: shutil.copyfileobj(a,b)

def install(progress):
    if TARGET.exists(): raise FileExistsError(f'Installation folder already exists: {TARGET}. Do not overwrite an existing installation. Remove the test installation manually before retrying.')
    TARGET.parent.mkdir(parents=True,exist_ok=True)
    TARGET.mkdir()
    with LOG.open('w',encoding='utf-8') as log:
        try:
            progress('Verifying and extracting application…')
            src=TARGET/'source'; src.mkdir()
            unpack(BASE/'source.zip',src)
            base=P(sys.executable).with_name('python.exe')
            run([base,'-I','-B',src/'scripts'/'verify_package.py'],log)
            progress('Checking Python and cryptographic dependency…')
            py=base
            if run([base,'-I','-B','-c',CHECK],log,check=False):
                progress('Installing dependency into a private Python environment…')
                env=TARGET/'runtime'; run([base,'-I','-B','-m','venv',env],log)
                py=env/'Scripts'/'python.exe'
                run([py,'-I','-B','-m','pip','--isolated','install','--index-url','https://pypi.org/simple','--only-binary=:all:','cryptography==46.0.4'],log)
                run([py,'-I','-B','-m','pip','--isolated','check'],log)
            run([py,'-I','-B','-c',CHECK],log)
            progress('Installing GOLD168.exe…')
            pyw=py.with_name('pythonw.exe')
            if not pyw.is_file(): raise RuntimeError('Python GUI executable is missing.')
            shutil.copyfile(BASE/'GOLD168.exe',TARGET/'GOLD168.exe')
            (TARGET/'python-path.txt').write_text(str(pyw),encoding='utf-8')
            progress('Creating Start menu shortcut…')
            menu=P(os.environ['APPDATA'])/'Microsoft'/'Windows'/'Start Menu'/'Programs'
            menu.mkdir(parents=True,exist_ok=True)
            shortcut=menu/'GOLD168 1.0 Prototype (Test).lnk'
            if shortcut.exists(): raise FileExistsError(f'Shortcut already exists: {shortcut}')
            ps=P(os.environ['SystemRoot'])/'System32'/'WindowsPowerShell'/'v1.0'/'powershell.exe'
            cmd="$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:G168_SHORTCUT);$s.TargetPath=$env:G168_EXE;$s.WorkingDirectory=$env:G168_ROOT;$s.Save()"
            env2=dict(ENV,G168_SHORTCUT=str(shortcut),G168_EXE=str(TARGET/'GOLD168.exe'),G168_ROOT=str(TARGET))
            try:
                subprocess.run([str(ps),'-NoProfile','-NonInteractive','-Command',cmd],env=env2,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,creationflags=FLAGS,check=True,timeout=60)
            except Exception as e:
                log.write(f'Shortcut creation failed (app remains installed): {e}\n');log.flush()
            progress('Installation complete.')
        except Exception:
            traceback.print_exc(file=log);log.flush()
            # Preserve failed install files and log. No recursive deletion of user files.
            raise

def main():
    root=tk.Tk();root.title('GOLD168 1.0 Prototype | Setup');root.geometry('590x350');root.resizable(False,False);root.configure(bg='#101b31')
    f=tk.Frame(root,bg='#101b31',padx=28,pady=22);f.pack(fill='both',expand=True)
    tk.Label(f,text='GOLD168',font=('Segoe UI',26,'bold'),fg='#d6b36a',bg='#101b31').pack(anchor='w')
    tk.Label(f,text='1.0 Prototype · VTM Labs | Windows test installation',font=('Segoe UI',11),fg='#e8edf5',bg='#101b31').pack(anchor='w',pady=(0,12))
    tk.Label(f,text='Install the desktop application for your private functional tests. Python with Tcl/Tk is required; the tested cryptography 46.0.4 dependency will be downloaded from PyPI if needed. No administrator access is required.',wraplength=525,justify='left',fg='#e8edf5',bg='#101b31',font=('Segoe UI',10)).pack(anchor='w')
    tk.Label(f,text=str(TARGET),wraplength=525,justify='left',fg='#b9c9e0',bg='#101b31',font=('Segoe UI',9)).pack(anchor='w',pady=8)
    status=tk.StringVar(value='Ready to install.');tk.Label(f,textvariable=status,fg='#d6b36a',bg='#101b31',wraplength=525,justify='left').pack(anchor='w',pady=6)
    progress=ttk.Progressbar(f,mode='indeterminate');progress.pack(fill='x',pady=(0,10))
    buttons=tk.Frame(f,bg='#101b31');buttons.pack(fill='x');q=queue.Queue();busy=False
    def poll():
        nonlocal busy
        try:
            while True:
                tag,val=q.get_nowait()
                if tag=='progress': status.set(val)
                else:
                    busy=False;progress.stop();cancel.configure(state='normal',text='Close')
                    if tag=='ok':
                        status.set('Installation complete. Select Open GOLD168.');start.configure(text='Open GOLD168',state='normal',command=lambda:subprocess.Popen([str(TARGET/'GOLD168.exe')],cwd=TARGET))
                    else:
                        status.set('Installation failed. See setup log.');messagebox.showerror('GOLD168 setup',f'{val}\n\nLog: {LOG}',parent=root)
        except queue.Empty: pass
        root.after(100,poll)
    def work():
        try:install(lambda s:q.put(('progress',s)));q.put(('ok',''))
        except Exception as e:q.put(('error',str(e)))
    def begin():
        nonlocal busy
        busy=True;start.configure(state='disabled');cancel.configure(state='disabled');progress.start(12);threading.Thread(target=work,daemon=False).start()
    def close():
        if not busy:root.destroy()
    start=ttk.Button(buttons,text='Install',command=begin);start.pack(side='right');cancel=ttk.Button(buttons,text='Cancel',command=close);cancel.pack(side='right',padx=8)
    root.protocol('WM_DELETE_WINDOW',close);root.after(100,poll);root.mainloop()
if __name__=='__main__':
    try:main()
    except Exception:
        LOG.write_text(traceback.format_exc(),encoding='utf-8');raise
