import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import tkinter.font as font
from pathlib import Path
from .model import Lab, PROFILES, EVIDENCE, evidence_text, ROOT, historical_summary, protected_output
from .preferences import config_path, load, save
BG='#0b1422'; PANEL='#142236'; INSET='#0d1929'; BORDER='#293d55'; FG='#f0f4fa'; MUTED='#a5b5cb'; GOLD='#e8c17a'; GREEN='#78dbb1'; RED='#ff9eaa'; SIDE='#101c2e'; SELECT='#23374d'
NAV_LABELS={'Files':'File encryption','Fixtures':'Fixture lab','Qualification':'Qualification','Evidence':'Evidence library','Settings':'Settings','About':'About GOLD168'}
class App:
    def __init__(self, root, lab, preferences_path=None):
        self.root=root; self.lab=lab; self.busy=False; self.pending=None; self.queue=[]; self.batch=[]; self.page='Fixtures'; self.nav={}; self.run_total=0; self.run_status='No qualification run yet'; self.run_scope=''; self.preferences_path=Path(preferences_path) if preferences_path is not None else config_path(); prefs=load(self.preferences_path)
        root.title('GOLD168  |  1.1 Prototype'); root.geometry('1160x790'); root.minsize(900,600); root.configure(bg=BG)
        root.protocol('WM_DELETE_WINDOW',self.close)
        try:
            self.app_icon=tk.PhotoImage(file=str(ROOT/'assets/gold168.png')); root.iconphoto(True,self.app_icon)
        except tk.TclError: pass
        self.family='Segoe UI' if 'Segoe UI' in font.families() else 'DejaVu Sans'; self.mono='Consolas' if 'Consolas' in font.families() else 'DejaVu Sans Mono'
        self.base=font.Font(family=self.family,size=11); self.small=font.Font(family=self.family,size=10); self.big=font.Font(family=self.family,size=22,weight='bold'); self.heading=font.Font(family=self.family,size=13,weight='bold'); self.code=font.Font(family=self.mono,size=10); self.metric_font=font.Font(family=self.family,size=23,weight='bold'); self.doc_heading=font.Font(family=self.family,size=15,weight='bold'); self.brand_font=font.Font(family=self.family,size=20,weight='bold')
        self.style=ttk.Style(root); self.style.theme_use('clam'); s=self.style
        s.configure('.',font=self.base,background=BG,foreground=FG); s.configure('TFrame',background=BG); s.configure('TLabel',background=BG,foreground=FG); s.configure('TButton',background=PANEL,foreground=FG,bordercolor=BORDER,padding=(12,8),focuscolor=GOLD); s.map('TButton',background=[('active',BORDER),('disabled',BG)],foreground=[('disabled',MUTED)]); s.configure('Gold.TButton',background=GOLD,foreground=BG,font=self.heading); s.map('Gold.TButton',background=[('active','#ffe0a0'),('disabled',BORDER)],foreground=[('disabled',MUTED)]); s.configure('TCombobox',fieldbackground=INSET,background=PANEL,foreground=FG,arrowcolor=GOLD,padding=6); s.map('TCombobox',fieldbackground=[('readonly',INSET)],foreground=[('readonly',FG)]); root.option_add('*TCombobox*Listbox.background',PANEL); root.option_add('*TCombobox*Listbox.foreground',FG); root.option_add('*TCombobox*Listbox.selectBackground',BORDER); s.configure('Horizontal.TProgressbar',background=GOLD,troughcolor=INSET,bordercolor=BORDER,lightcolor=GOLD,darkcolor=GOLD); s.configure('TCheckbutton',background=BG,foreground=FG); s.map('TCheckbutton',background=[('active',BG)]); s.configure('Treeview',background=INSET,fieldbackground=INSET,foreground=FG,rowheight=28); s.configure('Treeview.Heading',background=PANEL,foreground=FG); s.map('Treeview',background=[('selected',BORDER)]); s.configure('Vertical.TScrollbar',background=BORDER,troughcolor=BG,bordercolor=BG,arrowcolor=MUTED,relief='flat'); s.configure('Horizontal.TScrollbar',background=BORDER,troughcolor=BG,bordercolor=BG,arrowcolor=MUTED,relief='flat'); s.configure('TEntry',fieldbackground=INSET,foreground=FG,insertcolor=FG,padding=5)
        from .visual_theme import install_controls
        self.control_images=install_controls(root,s,ROOT/'assets/ui',BG,PANEL,INSET,BORDER,FG,MUTED,GOLD,self.base,self.heading)
        shell=tk.Frame(root,bg=BG); shell.pack(fill='both',expand=True)
        sidebar=tk.Frame(shell,bg=SIDE,width=224); self.sidebar=sidebar; sidebar.pack(side='left',fill='y'); sidebar.pack_propagate(False)
        self.brand_images={}
        for size in (64,88,112,144,176):
            self.brand_images[size]=tk.PhotoImage(file=str(ROOT/f'assets/gold168-mark-{size}.png'))
        self.nav_images={(name,state):tk.PhotoImage(file=str(ROOT/f'assets/ui/{name.lower()}-{state}.png')) for name in NAV_LABELS for state in ('normal','active')}
        self.brand=tk.Label(sidebar,image=self.brand_images[88],bg=SIDE,bd=0); self.brand.pack(pady=(18,0))
        self.label(sidebar,'E V A - G E N E S I S',fg=MUTED,bg=SIDE,font=self.small).pack()
        self.label(sidebar,'GOLD168',font=self.brand_font,fg=GOLD,bg=SIDE).pack(pady=(0,5))
        self.label(sidebar,'1.1 Prototype',fg=MUTED,bg=SIDE,font=self.small).pack(pady=(0,14))
        tk.Frame(sidebar,bg=BORDER,height=1).pack(fill='x',padx=16,pady=(0,10))
        self.label(sidebar,'WORKSPACE',fg=MUTED,bg=SIDE,font=self.small).pack(anchor='w',padx=20,pady=(0,6))
        for name in NAV_LABELS:
            b=tk.Button(sidebar,text=NAV_LABELS[name],image=self.nav_images[name,'normal'],compound='left',anchor='w',font=self.base,bg=SIDE,fg=FG,activebackground=SELECT,activeforeground=FG,relief='flat',bd=0,padx=12,pady=8,highlightthickness=1,highlightbackground=SIDE,highlightcolor=GOLD,command=lambda n=name:self.show(n)); b.pack(fill='x',padx=10,pady=2); self.nav[name]=b
            b.bind('<Enter>',lambda e,n=name:self.nav_hover(n,True)); b.bind('<Leave>',lambda e,n=name:self.nav_hover(n,False))
        foot=tk.Frame(sidebar,bg=SIDE); foot.pack(side='bottom',fill='x',padx=16,pady=12)
        tk.Frame(foot,bg=BORDER,height=1).pack(fill='x',pady=(0,9))
        self.label(foot,'●  Offline workspace',fg=GREEN,bg=SIDE,font=self.small).pack(anchor='w')
        self.label(foot,'VTM Labs  ·  2026',fg=MUTED,bg=SIDE,font=self.small).pack(anchor='w',pady=(3,0))
        self.brand_size=88
        self.sidebar_spacing=[(w,w.pack_info()['pady']) for w in sidebar.pack_slaves()]
        self.sidebar_compact=False
        self.content=tk.Frame(shell,bg=BG); self.content.pack(side='left',fill='both',expand=True,padx=24,pady=16)
        self.footer=tk.StringVar(value=f'Frozen handover verified  •  {len(lab.entries)} files  •  Offline'); footer=tk.Frame(self.content,bg=BG); footer.pack(side='bottom',fill='x',pady=(10,0)); tk.Frame(footer,bg=BORDER,height=1).pack(fill='x',pady=(0,6)); self.label(footer,textvariable=self.footer,fg=MUTED,font=self.small,anchor='w').pack(fill='x')
        self.page_host=tk.Frame(self.content,bg=BG); self.page_host.pack(fill='both',expand=True); self.body=None
        self.profile=tk.StringVar(value='G12'); self.fixture_id=tk.StringVar(value=lab.ids('G12')[0]); self.wrap=tk.BooleanVar(value=prefs['wrap']); self.scale=tk.StringVar(value=prefs['scale']); self.evidence_choice=tk.StringVar(value=next(iter(EVIDENCE))); self.apply_scale(persist=False); self.show('Fixtures'); root.bind('<MouseWheel>',self.wheel,add='+'); root.bind('<Button-4>',self.wheel,add='+'); root.bind('<Button-5>',self.wheel,add='+'); root.bind('<Configure>',self.resize_brand,add='+')
        for i,name in enumerate(NAV_LABELS,1): root.bind(f'<Alt-Key-{i}>',lambda e,n=name:self.show(n),add='+')
    def label(self,parent,text='',fg=FG,bg=BG,font=None,**kw): return tk.Label(parent,text=text,bg=bg,fg=fg,font=font or self.base,**kw)
    def heading_text(self,title,subtitle):
        eyebrow=tk.Frame(self.body,bg=BG); eyebrow.pack(fill='x',pady=(0,5)); self.label(eyebrow,'WORKBENCH  /  '+self.page.upper(),fg=GOLD,font=self.small).pack(side='left'); self.label(eyebrow,'  1.1 Prototype  ',fg=MUTED,bg=PANEL,font=self.small).pack(side='right')
        self.label(self.body,title,font=self.big).pack(anchor='w'); sub=self.label(self.body,subtitle,fg=MUTED,wraplength=565,justify='left',anchor='w'); sub.pack(anchor='w',fill='x',pady=(4,12))
        sub.bind('<Configure>',lambda e:sub.configure(wraplength=max(250,e.width-4)) if int(sub.cget('wraplength'))!=max(250,e.width-4) else None)
    def nav_hover(self,name,active):
        if name!=self.page and not self.busy: self.nav[name].configure(bg=SELECT if active else SIDE)
    def resize_brand(self,event):
        if event.widget is self.root:
            self.fit_sidebar(event.height)
    def fit_sidebar(self,height):
        # Use requested pixel dimensions, not the nominal DPI or font size.
        if height<100:return
        normal_size=64 if height<700 else 112
        required=0
        for w,pad in self.sidebar_spacing:
            h=w.winfo_reqheight()
            if w is self.brand:h+=normal_size-self.brand_size
            elif w in self.nav.values():h+=2*(8-int(w.cget('pady')))
            required+=h+(sum(map(int,pad)) if isinstance(pad,(tuple,list)) else 2*int(pad))
        compact=required>height
        size=64 if compact else normal_size
        if self.brand_size!=size:
            self.brand_size=size; self.brand.configure(image=self.brand_images[size])
        if self.sidebar_compact!=compact:
            self.sidebar_compact=compact
            for w,pad in self.sidebar_spacing:w.pack_configure(pady=0 if compact else pad)
            for w in self.nav.values():w.configure(pady=2 if compact else 8)
    def wheel(self,event):
        if self.page=='Evidence' or not hasattr(self,'scroll') or not self.scroll.winfo_exists():return
        w=event.widget
        while w is not None and w is not self.scroll and w is not self.body: w=getattr(w,'master',None)
        if w is None or isinstance(event.widget,ttk.Combobox):return
        delta=-1 if getattr(event,'num',None)==4 or getattr(event,'delta',0)>0 else 1
        self.scroll.yview_scroll(delta*3,'units'); return 'break'

    def button(self,parent,text,cmd,primary=False): return ttk.Button(parent,text=text,command=cmd,style='Gold.TButton' if primary else 'TButton')
    def show(self,page):
        if self.busy: return
        self.page=page
        for n,b in self.nav.items(): b.configure(bg=SELECT if n==page else SIDE,fg=GOLD if n==page else FG,image=self.nav_images[n,'active' if n==page else 'normal'],highlightbackground=BORDER if n==page else SIDE)
        for child in self.page_host.winfo_children(): child.destroy()
        self.actions=tk.Frame(self.page_host,bg=BG); self.actions.pack(side='bottom',fill='x')
        if page=='Evidence':
            self.body=tk.Frame(self.page_host,bg=BG); self.body.pack(fill='both',expand=True)
        else:
            self.scroll=tk.Canvas(self.page_host,bg=BG,highlightthickness=0)
            bar=ttk.Scrollbar(self.page_host,orient='vertical',command=self.scroll.yview)
            self.scroll.configure(yscrollcommand=bar.set); bar.pack(side='right',fill='y'); self.scroll.pack(fill='both',expand=True)
            self.body=tk.Frame(self.scroll,bg=BG); window=self.scroll.create_window(0,0,anchor='nw',window=self.body)
            self.body.bind('<Configure>',lambda e:self.scroll.configure(scrollregion=self.scroll.bbox('all')))
            self.scroll.bind('<Configure>',lambda e:self.scroll.itemconfigure(window,width=e.width))
        {'Files':self.files,'Fixtures':self.fixtures,'Qualification':self.qualification,'Evidence':self.evidence,'Settings':self.settings,'About':self.about}[page]()
    def card(self,parent):
        f=tk.Frame(parent,bg=PANEL,highlightthickness=1,highlightbackground=BORDER); return f
    def files(self):
        from .file_workspace import render
        render(self)
    def fixtures(self):
        self.heading_text('Fixture laboratory',f'Explore the frozen 168-bit architecture using {len(self.lab.ids())} recorded test vectors. Select a fixture, then compare the reference output.')
        controls=self.card(self.body); controls.pack(fill='x',pady=(0,12))
        left=tk.Frame(controls,bg=PANEL); left.pack(side='left',fill='x',padx=12,pady=10)
        self.label(left,'PROFILE',fg=MUTED,bg=PANEL,font=self.small).pack(anchor='w',pady=(0,4))
        tabs=tk.Frame(left,bg=PANEL); tabs.pack(anchor='w'); self.profile_tabs={}
        for p in PROFILES:
            b=ttk.Button(tabs,text=p,command=lambda p=p:self.choose_profile(p),style='Profile.TButton'); b.pack(side='left',padx=(0,5)); self.profile_tabs[p]=b
        right=tk.Frame(controls,bg=PANEL); right.pack(side='left',fill='x',expand=True,padx=(4,12),pady=10)
        self.label(right,'FIXTURE ID',fg=MUTED,bg=PANEL,font=self.small).pack(anchor='w',pady=(0,4)); self.fixture_combo=ttk.Combobox(right,state='readonly',textvariable=self.fixture_id,values=self.lab.ids(self.profile.get()),width=12); self.fixture_combo.pack(fill='x'); self.fixture_combo.bind('<<ComboboxSelected>>',lambda e:self.render_fixture()); browse=tk.Frame(right,bg=PANEL); browse.pack(fill='x',pady=(4,0)); self.prev_fixture=self.button(browse,'Previous',lambda:self.step_fixture(-1)); self.prev_fixture.pack(side='left'); self.next_fixture=self.button(browse,'Next',lambda:self.step_fixture(1)); self.next_fixture.pack(side='right'); self.fixture_position=self.label(browse,bg=PANEL,fg=MUTED,font=self.small); self.fixture_position.pack(side='left',expand=True)
        self.role=self.label(self.body,fg=GOLD,font=self.heading,wraplength=540,justify='left'); self.role.pack(anchor='w',pady=(0,8))
        self.fixture_card=self.card(self.body); self.fixture_card.pack(fill='both',expand=True)
        self.label(self.fixture_card,'Reference comparison',fg=FG,bg=PANEL,font=self.heading).pack(anchor='w',padx=15,pady=(12,0)); self.label(self.fixture_card,'Recorded values  •  Read only',fg=MUTED,bg=PANEL,font=self.small).pack(anchor='w',padx=15,pady=(0,4))
        self.fields={}
        for name in ('Test key (32 bytes)','Recorded input (21 bytes)','Expected output (21 bytes)','Expanded-key SHA-256','Computed output (21 bytes)'):
            self.label(self.fixture_card,name,fg=MUTED,bg=PANEL,font=self.small).pack(anchor='w',padx=15,pady=(4,0)); v=tk.StringVar(); ent=tk.Entry(self.fixture_card,textvariable=v,readonlybackground=INSET,fg=FG,font=self.code,relief='flat',state='readonly',highlightthickness=1,highlightbackground=BORDER,highlightcolor=GOLD); ent.pack(fill='x',padx=15,pady=(3,1),ipady=3); self.fields[name]=v
        self.fixture_status=self.label(self.actions,bg=BG,fg=GOLD,font=self.heading,wraplength=550,justify='left',anchor='w'); self.fixture_status.pack(fill='x',pady=(8,0)); self.fixture_status.bind('<Configure>',lambda e:self.fixture_status.configure(wraplength=max(200,e.width-4)) if int(self.fixture_status.cget('wraplength'))!=max(200,e.width-4) else None); tk.Frame(self.fixture_card,bg=PANEL,height=12).pack()
        row=tk.Frame(self.actions,bg=BG); row.pack(fill='x',pady=(7,0)); self.verify_button=self.button(row,'Verify selected fixture',self.run_selected,True); self.verify_button.pack(side='left'); self.button(row,'Qualification suite',lambda:self.show('Qualification')).pack(side='right'); self.render_fixture()
    def step_fixture(self,step):
        ids=self.lab.ids(self.profile.get()); i=ids.index(self.fixture_id.get()); self.fixture_id.set(ids[max(0,min(len(ids)-1,i+step))]); self.render_fixture()
    def choose_profile(self,p):
        self.profile.set(p); self.select_profile()
    def select_profile(self): self.fixture_combo.configure(values=self.lab.ids(self.profile.get())); self.fixture_id.set(self.lab.ids(self.profile.get())[0]); self.render_fixture()
    def render_fixture(self):
        for p,b in self.profile_tabs.items(): b.configure(style='ProfileActive.TButton' if p==self.profile.get() else 'Profile.TButton')
        f=self.lab.fixture(self.fixture_id.get()); ids=self.lab.ids(f.profile); i=ids.index(f.id); self.fixture_position.configure(text=f'{i+1}/{len(ids)}'); self.prev_fixture.state(['disabled' if i==0 else '!disabled']); self.next_fixture.state(['disabled' if i==len(ids)-1 else '!disabled']); self.role.configure(text=f'{f.profile}  /  {PROFILES[f.profile]}  /  {f.profile[1:]} rounds')
        for label, value in {'Test key (32 bytes)': f.key, 'Recorded input (21 bytes)': f.input, 'Expected output (21 bytes)': f.output, 'Expanded-key SHA-256': f.expanded_key_sha256}.items():
            self.fields[label].set(value)
        r=self.lab.results.get(f.id); self.fields['Computed output (21 bytes)'].set(r.computed_output if r else 'Not run'); self.fixture_status.configure(text=('NOT RUN  /  Ready for verification' if r is None else ('PASS' if r.passed else 'FAIL')+f'  /  Forward: {"PASS" if r.forward else "FAIL"}  •  Inverse: {"PASS" if r.inverse else "FAIL"}  •  Expansion: {"PASS" if r.expansion else "FAIL"}'),fg=GOLD if r is None else GREEN if r.passed else RED)
    def run_selected(self):
        try: self.lab.run(self.fixture_id.get()); self.render_fixture()
        except Exception as e: messagebox.showerror('Verification failed',str(e),parent=self.root)
    def qualification(self):
        self.heading_text('Functional qualification','Run the frozen Python reference against recorded outputs, inverse inputs and expansion hashes. Results below are from this session only.')
        run_card=self.card(self.body); run_card.pack(fill='x',pady=(0,12))
        self.label(run_card,'CURRENT RUN',fg=MUTED,bg=PANEL,font=self.small).pack(anchor='w',padx=14,pady=(10,2))
        top=tk.Frame(run_card,bg=PANEL); top.pack(fill='x',padx=14)
        self.current=self.label(top,font=self.heading,fg=GOLD,bg=PANEL); self.current.pack(side='left',anchor='w'); self.percent=self.label(top,font=self.metric_font,fg=GOLD,bg=PANEL); self.percent.pack(side='right'); self.progress=ttk.Progressbar(run_card,maximum=1); self.progress.pack(fill='x',padx=14,pady=(4,8)); self.batch_status=self.label(run_card,fg=MUTED,bg=PANEL,wraplength=520,justify='left'); self.batch_status.pack(anchor='w',padx=14,pady=(0,10))
        metrics=tk.Frame(self.body,bg=BG); metrics.pack(fill='x',pady=(0,10)); self.metric={}
        for i,(name,color) in enumerate((('Session coverage',FG),('Passed',GREEN),('Failed',RED))):
            metrics.columnconfigure(i,weight=1,uniform='metric'); c=self.card(metrics); c.grid(row=0,column=i,sticky='nsew',padx=(0,7) if i<2 else 0); self.label(c,name,bg=PANEL,fg=MUTED,font=self.small).pack(anchor='w',padx=10,pady=(8,0)); self.metric[name]=self.label(c,bg=PANEL,fg=color,font=self.metric_font); self.metric[name].pack(anchor='w',padx=10,pady=(0,7))
        self.summary=self.label(self.body,font=self.small,fg=MUTED); self.summary.pack(anchor='w',pady=(0,6))
        self.label(self.body,'Profile breakdown',font=self.heading).pack(anchor='w',pady=(4,7))
        self.table=ttk.Treeview(self.body,columns=('profile','completed','passed','failed'),show='headings',height=3); self.table.pack(fill='x');
        for n,w in [('profile',100),('completed',120),('passed',100),('failed',100)]: self.table.heading(n,text=n.title()); self.table.column(n,width=w,anchor='center')
        for i,p in enumerate(PROFILES): self.table.insert('','end',iid=p,values=(p,0,0,0),tags=('even' if i%2==0 else 'odd',))
        self.table.tag_configure('even',background=PANEL); self.table.tag_configure('odd',background=INSET)
        r=tk.Frame(self.actions,bg=BG); r.pack(fill='x',pady=(8,0)); self.run_all=self.button(r,f'Run all {len(self.lab.ids())} fixtures',lambda:self.start(self.lab.ids()),True); self.run_all.grid(row=0,column=0,sticky='w',pady=2); self.run_profile=self.button(r,'Run '+self.profile.get(),lambda:self.start(self.lab.ids(self.profile.get()))); self.run_profile.grid(row=0,column=1,sticky='w',padx=8,pady=2); self.stop=self.button(r,'Stop',self.cancel); self.stop.grid(row=1,column=0,sticky='w',pady=2); self.stop.state(['disabled']); self.export_button=self.button(r,'Export results',self.export); self.export_button.grid(row=1,column=1,sticky='w',padx=8,pady=2); r.bind('<Configure>',lambda e:self.arrange_actions(r)); self.refresh();
        note=self.card(self.body); note.pack(fill='x',pady=(12,8)); self.label(note,'Recorded historical evidence (not this session)',fg=GOLD,bg=PANEL,font=self.heading).pack(anchor='w',padx=12,pady=(12,5)); self.label(note,historical_summary(),bg=PANEL,fg=MUTED,justify='left',wraplength=565).pack(anchor='w',padx=12,pady=(0,12))
    def arrange_actions(self,row):
        buttons=(self.run_all,self.run_profile,self.stop,self.export_button)
        single=row.winfo_width()>=sum(b.winfo_reqwidth() for b in buttons)+36
        if getattr(row,'single',None)==single:return
        row.single=single
        for i,b in enumerate(buttons): b.grid_configure(row=0 if single else i//2,column=i if single else i%2,padx=(0,8),pady=2)
    def refresh(self):
        n=len(self.lab.results); passed=sum(r.passed for r in self.lab.results.values()); self.summary.configure(text=f'Session coverage: {n} / {len(self.lab.ids())}   |   {passed} passed   |   {n-passed} failed',fg=RED if n-passed else MUTED); self.progress.configure(maximum=max(1,self.run_total),value=len(self.batch)); self.current.configure(text=f'Current run: {len(self.batch)} / {self.run_total}' + (f'  |  {self.run_scope}' if self.run_scope else '')); self.batch_status.configure(text=self.run_status); self.percent.configure(text=f'{len(self.batch)*100/self.run_total:.0f}%' if self.run_total else '0%'); self.metric['Session coverage'].configure(text=f'{n}/{len(self.lab.ids())}'); self.metric['Passed'].configure(text=str(passed)); self.metric['Failed'].configure(text=str(n-passed))
        for p in PROFILES:
            rr=[r for r in self.lab.results.values() if r.profile==p]; a=sum(r.passed for r in rr); self.table.item(p,values=(p,f'{len(rr)} / {len(self.lab.ids(p))}',a,len(rr)-a))
    def start(self,ids):
        if self.busy:return
        self.queue=list(ids); self.batch=[]; self.run_total=len(self.queue); self.run_scope='All profiles' if self.run_total==len(self.lab.ids()) else self.lab.fixture(self.queue[0]).profile if self.queue else 'Empty'; self.run_status='Running qualification'; self.busy=True; self.refresh()
        for b in (self.run_all,self.run_profile,self.export_button): b.state(['disabled'])
        for b in self.nav.values(): b.configure(state='disabled')
        self.stop.state(['!disabled']); self.pending=self.root.after(1,self.tick)
    def tick(self):
        self.pending=None
        if not self.busy:return
        try:
            for _ in range(min(12,len(self.queue))): self.batch.append(self.lab.run(self.queue.pop(0)))
            self.run_status=f'Running: {len(self.batch)} checked, {len(self.queue)} remaining'; self.refresh()
            if self.queue:self.pending=self.root.after(1,self.tick)
            else:self.finish('Completed')
        except Exception as e:self.finish('ERROR: '+str(e))
    def finish(self,reason):
        if self.pending is not None: self.root.after_cancel(self.pending); self.pending=None
        self.busy=False; self.queue=[]; self.run_status=f'{reason}  /  {len(self.batch)} checked, {sum(not r.passed for r in self.batch)} failed'; self.refresh(); self.stop.state(['disabled']);
        for b in (self.run_all,self.run_profile,self.export_button):b.state(['!disabled'])
        for b in self.nav.values():b.configure(state='normal')
    def cancel(self):
        if self.busy:self.finish('Stopped by user')
    def export(self):
        if self.busy:return
        path=filedialog.asksaveasfilename(parent=self.root,defaultextension='.json',filetypes=[('JSON metadata','*.json'),('CSV table','*.csv')],initialfile='gold168-fixture-results.json')
        if not path:return
        try:
            dest=Path(path).resolve()
            if dest.suffix.lower() not in ('.json','.csv'): raise ValueError('Export requires a .json or .csv filename')
            if protected_output(dest): raise ValueError('Choose a location outside the application and reference directories')
            dest.write_bytes((self.lab.export_csv() if dest.suffix.lower()=='.csv' else self.lab.export()).encode('utf-8')); self.footer.set('Test metadata exported successfully')
        except Exception as e:messagebox.showerror('Export failed',str(e),parent=self.root)
    def evidence(self):
        self.heading_text('Scientific evidence','Specifications, mathematical notes and qualification records.')
        select=tk.Frame(self.body,bg=BG); select.pack(fill='x',pady=(0,8)); c=ttk.Combobox(select,state='readonly',textvariable=self.evidence_choice,values=tuple(EVIDENCE)); c.pack(side='left',fill='x',expand=True); self.copy_evidence_button=self.button(select,'Copy document',self.copy_evidence); self.copy_evidence_button.pack(side='right',padx=(8,0)); c.bind('<<ComboboxSelected>>',lambda e:self.render_evidence())
        find=tk.Frame(self.body,bg=BG); find.pack(fill='x',pady=(0,8)); self.search=tk.StringVar(); self.label(find,'Find in document',fg=MUTED,font=self.small).pack(side='left',padx=(0,8)); self.search_entry=ttk.Entry(find,textvariable=self.search); self.search_entry.pack(side='left',fill='x',expand=True); self.search_entry.bind('<Return>',lambda e:self.find_evidence()); self.button(find,'Find next',self.find_evidence).pack(side='left',padx=6); self.button(find,'Clear',self.clear_find).pack(side='left'); self.search_status=self.label(self.body,fg=MUTED,font=self.small); self.search_status.pack(anchor='w',pady=(0,5))
        frame=tk.Frame(self.body,bg=INSET); frame.pack(fill='both',expand=True); self.doc=tk.Text(frame,state='disabled',bg=INSET,fg=FG,font=self.base,wrap='word' if self.wrap.get() else 'none',padx=14,pady=14,relief='flat',highlightthickness=1,highlightbackground=BORDER); v=ttk.Scrollbar(frame,orient='vertical',command=self.doc.yview); h=ttk.Scrollbar(frame,orient='horizontal',command=self.doc.xview); self.doc.configure(yscrollcommand=v.set,xscrollcommand=h.set); v.pack(side='right',fill='y'); h.pack(side='bottom',fill='x'); self.doc.pack(fill='both',expand=True); self.doc.tag_configure('heading',foreground=GOLD,font=self.doc_heading,spacing1=7,spacing3=3); self.doc.tag_configure('match',background=GOLD,foreground=BG); self.render_evidence()
    def copy_evidence(self):
        if not self.evidence_loaded: return
        self.root.clipboard_clear(); self.root.clipboard_append(self.doc.get('1.0','end-1c')); self.footer.set('Scientific document copied')
    def render_evidence(self):
        self.evidence_loaded=False
        self.doc.configure(state='normal')
        try:
            self.doc.delete('1.0','end')
            content=evidence_text(self.evidence_choice.get())
            self.doc.insert('1.0',content)
            for n,line in enumerate(content.splitlines(),1):
                if line.startswith(('# ','## ','### ')):self.doc.tag_add('heading',f'{n}.0',f'{n}.end')
            self.evidence_loaded=True
            status=f'{len(content.splitlines()):,} lines  •  Document text  •  Read only'
        except Exception as exc:
            self.doc.delete('1.0','end')
            self.doc.insert('1.0',f'Unable to load evidence: {self.evidence_choice.get()}\n{type(exc).__name__}: {exc}')
            status='Evidence load failed  •  Read only'
        finally:
            self.doc.configure(state='disabled'); self.copy_evidence_button.state(['!disabled' if self.evidence_loaded else 'disabled'])
        self.doc.yview_moveto(0); self.clear_find(); self.search_status.configure(text=status)
    def clear_find(self):
        self.search.set(''); self.doc.tag_remove('match','1.0','end'); self.search_cursor='1.0'; self.last_query=''; self.search_status.configure(text='Search within this document')
    def find_evidence(self):
        q=self.search.get().strip()
        if not q:self.clear_find();return
        if q!=self.last_query:self.search_cursor='1.0';self.last_query=q
        self.doc.tag_remove('match','1.0','end'); count=tk.IntVar(); pos=self.doc.search(q,self.search_cursor,stopindex='end',nocase=True,count=count)
        wrapped=False
        if not pos and self.search_cursor!='1.0':pos=self.doc.search(q,'1.0',stopindex='end',nocase=True,count=count);wrapped=True
        if pos:
            end=f'{pos}+{count.get()}c'; self.doc.tag_add('match',pos,end); self.doc.see(pos); self.search_cursor=self.doc.index(end);self.search_status.configure(text='Match at line '+pos.split('.')[0]+(' (wrapped)' if wrapped else ''))
        else:self.search_status.configure(text='No matching text')
    def settings(self):
        self.heading_text('Application settings','Customise your workspace. Display preferences are saved automatically.')
        display=self.card(self.body); display.pack(fill='x',pady=(0,12)); inner=tk.Frame(display,bg=PANEL); inner.pack(fill='x',padx=16,pady=14)
        self.label(inner,'Appearance',font=self.heading,bg=PANEL).pack(anchor='w'); self.label(inner,'Text size',fg=MUTED,bg=PANEL).pack(anchor='w',pady=(12,3)); c=ttk.Combobox(inner,state='readonly',textvariable=self.scale,values=('Standard','Large')); c.pack(anchor='w',pady=(0,10)); c.bind('<<ComboboxSelected>>',lambda e:self.apply_scale()); ttk.Checkbutton(inner,text='Wrap scientific evidence text',variable=self.wrap,command=self.persist_preferences,style='Panel.TCheckbutton').pack(anchor='w',pady=(4,0))
        status=self.card(self.body); status.pack(fill='x'); self.label(status,'Workspace information',font=self.heading,bg=PANEL).pack(anchor='w',padx=16,pady=(14,8))
        for k,v in [('Theme','Midnight navy / Gold'),('Engine','Frozen Python reference'),('Fixture input','Read-only'),('Qualification data','Session memory only')]:
            row=tk.Frame(status,bg=PANEL); row.pack(fill='x',padx=16,pady=5); self.label(row,k,fg=MUTED,bg=PANEL).pack(side='left'); self.label(row,v,bg=PANEL).pack(side='right')
        tk.Frame(status,bg=PANEL,height=10).pack()
    def apply_scale(self,persist=True):
        large=self.scale.get()=='Large'
        for f,n in ((self.base,11),(self.small,10),(self.big,22),(self.heading,13),(self.code,10),(self.metric_font,23),(self.doc_heading,15),(self.brand_font,20)):f.configure(size=n+(2 if large else 0))
        self.root.update_idletasks(); self.sidebar.configure(width=max(224,max(b.winfo_reqwidth() for b in self.nav.values())+20)); self.fit_sidebar(self.root.winfo_height())
        if persist: self.persist_preferences()
    def persist_preferences(self):
        try:
            path=self.preferences_path.resolve(); package=ROOT.resolve()
            if path==package or package in path.parents: raise ValueError('Preferences must remain outside the package')
            save(path,self.scale.get(),self.wrap.get()); self.footer.set('Display preferences saved locally')
        except (OSError,ValueError) as e: self.footer.set('Could not save display preferences: '+str(e))
    def about(self):
        self.heading_text('About GOLD168','Version 1.1 Prototype  /  VTM Labs')
        card=self.card(self.body); card.pack(fill='x',pady=(0,12))
        hero=tk.Frame(card,bg=PANEL); hero.pack(fill='x',padx=15,pady=(12,4)); tk.Label(hero,image=self.brand_images[144],bg=PANEL,bd=0).pack(side='left'); brand=tk.Frame(hero,bg=PANEL); brand.pack(side='left',fill='x',expand=True,padx=10); self.label(brand,'EVA-GENESIS',bg=PANEL,fg=MUTED,font=self.small).pack(anchor='w'); self.label(brand,'GOLD168',bg=PANEL,fg=GOLD,font=self.big).pack(anchor='w'); self.label(brand,'Symmetric Cryptographic Architecture',bg=PANEL,wraplength=320,justify='left').pack(anchor='w'); self.label(brand,'Designed by Dr. Ralph Clayton  |  VTM Labs · 2026',bg=PANEL,fg=MUTED,wraplength=320,justify='left',font=self.small).pack(anchor='w',pady=(4,0))
        for title,body in [('Architecture','Specification 1.1 · G12, G20 and G24.'),('File format','G168FILE v2 (opens v1 files) · GOLD168 key wrapping with AES-256-GCM file data.'),('Security statement','GOLD168 has undergone extensive mathematical, functional and implementation testing. No full-round cryptographic break has been identified in our testing to date. We welcome independent third-party review of the cryptographic architecture and source code.'),('Documentation','Specification, mathematical foundations, provenance and qualification records.'),('Workspace','File encryption, 900 recorded test vectors, three profiles, functional qualification, scientific evidence and result export.')]:
            self.label(card,title,font=self.heading,fg=GOLD,bg=PANEL).pack(anchor='w',padx=15,pady=(12,3)); self.label(card,body,fg=FG,bg=PANEL,wraplength=550,justify='left').pack(anchor='w',padx=15,pady=(0,8))
        self.button(self.body,'Open documentation',lambda:self.show('Evidence')).pack(anchor='w')
    def close(self):
        if getattr(self,'file_worker',None) is not None:
            from .file_workspace import cancel
            cancel(self); self.file_status.configure(text='Cancelling file operation; close after it stops.'); return
        if self.pending is not None: self.root.after_cancel(self.pending)
        self.busy=False; self.root.destroy()
def enable_windows_dpi():
    # Request system DPI awareness before Tk initialises on Windows; no forced Tk scaling.
    import sys
    if sys.platform=='win32':
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError,OSError):pass
def main():
    enable_windows_dpi()
    root=tk.Tk(); root.withdraw()
    try: lab=Lab(); application=App(root,lab); application.show('Files')
    except Exception as e: messagebox.showerror('GOLD168 startup blocked',str(e),parent=root); root.destroy(); raise SystemExit(1)
    root.deiconify(); root.mainloop()
