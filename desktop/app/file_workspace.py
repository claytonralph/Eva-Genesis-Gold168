"""Tk workspace for one explicitly selected file; worker never touches Tk."""
import queue, threading, tkinter as tk
from pathlib import Path
from tkinter import ttk, filedialog, messagebox
from .file_vault import process, backend, Cancelled, VaultError, _password

class ProgressMailbox:
    """Coalesce chunk progress so a slow GUI cannot accumulate thousands of events."""
    def __init__(self):
        self._lock=threading.Lock(); self._latest=None
    def update(self,n,total):
        with self._lock: self._latest=(n,total)
    def take(self):
        with self._lock:
            result=self._latest; self._latest=None
            return result

def render(app):
    from .ui import BG,PANEL,FG,MUTED,GOLD,RED
    app.heading_text('File encryption','Encrypt or decrypt a selected file using the GOLD168 hybrid container.')
    app.file_mode=tk.StringVar(value='Encrypt'); app.file_src=tk.StringVar(); app.file_dst=tk.StringVar(); app.file_password=tk.StringVar(); app.file_confirm=tk.StringVar(); app.file_profile=tk.StringVar(value='G20')
    card=app.card(app.body); card.pack(fill='x',pady=(0,10)); inner=tk.Frame(card,bg=PANEL); inner.pack(fill='x',padx=14,pady=12); inner.columnconfigure(0,weight=1)
    def label(text): app.label(inner,text,fg=MUTED,bg=PANEL,font=app.small).pack(anchor='w',pady=(8,3))
    controls=[]
    label('OPERATION'); modes=ttk.Combobox(inner,state='readonly',textvariable=app.file_mode,values=('Encrypt','Decrypt')); modes.pack(fill='x'); controls.append(modes)
    def choose_input():
        name=filedialog.askopenfilename(parent=app.root)
        if name:
            app.file_src.set(name)
            p=Path(name)
            suggested=str(p)+'.g168' if app.file_mode.get()=='Encrypt' else str(p.with_suffix('')) if p.suffix.lower()=='.g168' and p.stem else ''
            app.file_dst.set(suggested)
    def choose_output():
        name=filedialog.asksaveasfilename(parent=app.root,defaultextension='.g168' if app.file_mode.get()=='Encrypt' else '')
        if name: app.file_dst.set(name)
    def path_row(text,var,cmd):
        label(text); row=tk.Frame(inner,bg=PANEL); row.pack(fill='x'); entry=ttk.Entry(row,textvariable=var); entry.pack(side='left',fill='x',expand=True); browse=app.button(row,'Browse',cmd); browse.pack(side='right',padx=(8,0)); controls.extend((entry,browse))
    path_row('INPUT FILE',app.file_src,choose_input); path_row('NEW OUTPUT FILE',app.file_dst,choose_output)
    label('PASSWORD'); password=ttk.Entry(inner,textvariable=app.file_password,show='•'); password.pack(fill='x'); controls.append(password)
    label('CONFIRM PASSWORD (encryption only)'); confirm=ttk.Entry(inner,textvariable=app.file_confirm,show='•'); confirm.pack(fill='x'); controls.append(confirm)
    label('GOLD168 KEY-WRAP PROFILE (encryption only)'); profile=ttk.Combobox(inner,state='readonly',textvariable=app.file_profile,values=('G12','G20','G24')); profile.pack(fill='x'); controls.append(profile); app.file_controls=controls
    def mode_change(*_):
        enc=app.file_mode.get()=='Encrypt'; confirm.configure(state='normal' if enc else 'disabled'); profile.configure(state='readonly' if enc else 'disabled'); app.file_dst.set(''); app.file_confirm.set('')
    modes.bind('<<ComboboxSelected>>',mode_change)
    app.label(app.body,'GOLD168 key wrapping  •  AES-256-GCM file data  •  Password-derived keys',fg=GOLD,wraplength=500,justify='left').pack(anchor='w',pady=(4,8))
    app.file_status=app.label(app.actions,'Ready',fg=MUTED,wraplength=500,justify='left',anchor='w'); app.file_status.pack(fill='x'); app.file_progress=ttk.Progressbar(app.actions,maximum=100); app.file_progress.pack(fill='x',pady=(4,6))
    row=tk.Frame(app.actions,bg=BG); row.pack(fill='x'); app.file_start=app.button(row,'Start operation',lambda: start(app),True); app.file_start.pack(side='left'); app.file_stop=app.button(row,'Cancel',lambda:cancel(app)); app.file_stop.pack(side='right'); app.file_stop.state(['disabled'])
    try: backend()
    except Exception as e: app.file_status.configure(text=str(e),fg=RED); app.file_start.state(['disabled'])

def cancel(app):
    from .ui import MUTED
    if getattr(app,'file_worker',None) is None:return
    app.file_cancel.set()
    app.file_stop.state(['disabled'])
    app.file_status.configure(text='Cancelling…',fg=MUTED)

def start(app):
    from .ui import GREEN,RED,MUTED
    if app.busy:return
    pw=app.file_password.get(); decrypt=app.file_mode.get()=='Decrypt'
    if not app.file_src.get() or not app.file_dst.get() or (not decrypt and pw!=app.file_confirm.get()):
        app.file_status.configure(text='Select input and output; confirm the encryption password.',fg=RED); return
    try: _password(pw,not decrypt,normalize=not decrypt)
    except (VaultError,UnicodeError) as exc:
        app.file_status.configure(text=str(exc),fg=RED); return
    src,dst=app.file_src.get(),app.file_dst.get(); profile=int(app.file_profile.get()[1:]); app.file_password.set(''); app.file_confirm.set('')
    app.busy=True; app.file_cancel=threading.Event(); messages=queue.Queue(); progress=ProgressMailbox(); app.file_progress['value']=0; app.file_status.configure(text='Preparing file operation…',fg=MUTED); app.file_start.state(['disabled']); app.file_stop.state(['!disabled'])
    saved_states=[(w,w.state()) for w in app.file_controls]
    for w,_ in saved_states:w.state(['disabled'])
    nav_states=[(b,b.cget('state')) for b in app.nav.values()]
    for b,_ in nav_states: b.configure(state='disabled')
    def work():
        try: messages.put(('done',process(src,dst,pw,decrypt=decrypt,profile=profile,cancel=app.file_cancel.is_set,progress=progress.update)))
        except Cancelled as exc: messages.put(('cancelled',str(exc) or 'Cancelled; no output published.'))
        except Exception as exc: messages.put(('error',str(exc) or type(exc).__name__))
    def finish(kind,value):
        # An invalid backend response must not strand controls or claim success.
        if kind=='done':
            output=value.get('output') if isinstance(value,dict) else None
            if isinstance(output,str) and output:
                value='Completed: '+output
            else:
                kind,value='error','Unexpected operation result; check the destination before retrying.'
        app.busy=False; app.file_worker=None; app.file_start.state(['!disabled']); app.file_stop.state(['disabled'])
        app.file_status.configure(text=value,fg=GREEN if kind=='done' else MUTED if kind=='cancelled' else RED)
        if kind=='done':app.file_progress['value']=100
        for w,states in saved_states:
            w.state(['!disabled'])
            if 'disabled' in states:w.state(['disabled'])
        for b,state in nav_states: b.configure(state=state)
    def poll():
        update=progress.take()
        if update is not None:
            n,t=update; app.file_progress['value']=100*n/max(t,1)
            if not app.file_cancel.is_set():app.file_status.configure(text=f'{n:,} / {t:,} bytes processed',fg=MUTED)
        try: kind,value=messages.get_nowait()
        except queue.Empty:
            app.root.after(50,poll); return
        finish(kind,value)
    try:
        app.file_worker=threading.Thread(target=work,daemon=False)
        app.file_worker.start()
    except Exception as exc:
        finish('error','Could not start file operation: '+(str(exc) or type(exc).__name__))
        return
    app.root.after(50,poll)
