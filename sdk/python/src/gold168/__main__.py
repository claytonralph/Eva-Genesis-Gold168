"""Command-line interface. Passwords are not accepted as command arguments."""
import argparse, getpass, json, sys
from . import encrypt_file, decrypt_file, verify_vectors, __version__

def main():
    p=argparse.ArgumentParser(prog='gold168',description='GOLD168 1.1 Prototype');p.add_argument('--version',action='version',version=__version__)
    sub=p.add_subparsers(dest='command',required=True)
    for cmd in ('encrypt','decrypt'):
        x=sub.add_parser(cmd);x.add_argument('source');x.add_argument('destination');x.add_argument('--password-stdin',action='store_true',help='Read the exact UTF-8 password bytes from stdin (no newline added or removed).')
        if cmd=='encrypt':x.add_argument('--profile',type=int,choices=(12,20,24),default=20)
    x=sub.add_parser('verify');x.add_argument('--profile',choices=('G12','G20','G24'))
    a=p.parse_args()
    try:
        if a.command=='verify':
            report=verify_vectors(a.profile);print(json.dumps(report));return 0 if report['failed']==0 else 1
        if a.password_stdin:
            raw=sys.stdin.buffer.read(1025)
            if len(raw)>1024:raise ValueError('Password exceeds 1024 UTF-8 bytes.')
            password=raw.decode('utf-8')
        else:
            if not sys.stdin.isatty():raise ValueError('Interactive input requires a terminal; use --password-stdin with a private pipe.')
            password=getpass.getpass('Password: ')
            if a.command=='encrypt' and password!=getpass.getpass('Confirm password: '):raise ValueError('Passwords do not match.')
        f=encrypt_file if a.command=='encrypt' else decrypt_file
        kwargs={'profile':a.profile} if a.command=='encrypt' else {}
        print(json.dumps(f(a.source,a.destination,password,**kwargs)));return 0
    except (ValueError,OSError,UnicodeError) as exc:
        print(f'GOLD168: {exc}',file=sys.stderr);return 1

if __name__=='__main__':raise SystemExit(main())
