"""Presentation-only Tk theme. Uses bundled artwork; no runtime image libraries."""
import tkinter as tk


def install_controls(root, style, assets, bg, panel, inset, border, fg, muted, gold, base, heading):
    images={n:tk.PhotoImage(master=root,file=str(assets/(n+'.png'))) for n in ('button','button-hover','button-focus','button-disabled','gold','gold-hover','gold-focus','gold-disabled')}
    for name,prefix in [('TButton','button'),('Gold.TButton','gold')]:
        element='Gold168.'+prefix+'.surface'
        style.element_create(element,'image',images[prefix],('disabled',images[prefix+'-disabled']),('focus',images[prefix+'-focus']),('active',images[prefix+'-hover']),border=10,padding=0,sticky='nsew')
        style.layout(name,[(element,{'sticky':'nsew','children':[('Button.padding',{'sticky':'nsew','children':[('Button.label',{'sticky':'nsew'})]})]})])
        style.configure(name,padding=(14,9),width=0,background=bg,font=heading if prefix=='gold' else base,foreground=bg if prefix=='gold' else fg,anchor='center')
        style.map(name,background=[('active',bg),('disabled',bg),('!disabled',bg)],foreground=[('disabled',muted),('!disabled',bg if prefix=='gold' else fg)])
    for name,parent in [('Profile.TButton','TButton'),('ProfileActive.TButton','Gold.TButton')]:
        style.layout(name,style.layout(parent)); style.configure(name,width=4,padding=(10,6),font=base,background=panel,foreground=bg if 'Active' in name else fg); style.map(name,background=[('!disabled',panel)],foreground=[('disabled',muted),('!disabled',bg if 'Active' in name else fg)])
    # Dark native controls without the default light bevels.
    style.configure('TCombobox',padding=(9,7),bordercolor=border,lightcolor=inset,darkcolor=inset,arrowcolor=gold,fieldbackground=inset,background=panel,foreground=fg)
    style.map('TCombobox',bordercolor=[('focus',gold)],lightcolor=[('focus',gold)],darkcolor=[('focus',gold)],background=[('active',border)])
    style.configure('TEntry',padding=(8,7),bordercolor=border,lightcolor=inset,darkcolor=inset,fieldbackground=inset)
    style.map('TEntry',bordercolor=[('focus',gold)])
    style.configure('Treeview',bordercolor=border,lightcolor=border,darkcolor=border,rowheight=32)
    style.configure('Treeview.Heading',bordercolor=border,lightcolor=panel,darkcolor=panel,padding=(8,7),font=base)
    style.map('Treeview.Heading',background=[('active',border)])
    for orient in ('Vertical','Horizontal'):
        style.configure(orient+'.TScrollbar',background=border,troughcolor=bg,bordercolor=bg,lightcolor=border,darkcolor=border,arrowcolor=muted,arrowsize=10,width=9,gripcount=0)
        style.map(orient+'.TScrollbar',background=[('active',muted)])
    style.configure('Horizontal.TProgressbar',thickness=10,background=gold,troughcolor=inset,bordercolor=inset,lightcolor=gold,darkcolor=gold)
    style.configure('Panel.TCheckbutton',background=panel,foreground=fg,indicatorcolor=inset,indicatorbackground=inset)
    style.map('Panel.TCheckbutton',background=[('active',panel)],indicatorcolor=[('selected',gold)])
    return images
