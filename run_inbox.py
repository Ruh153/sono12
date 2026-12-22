#!/usr/bin/env python3
"""Run by GitHub Actions: convert every .scp in the *draft* release named "inbox"."""
import json,os,re,subprocess,sys,tempfile
import convert

REPO=os.environ['REPO']
TEMPLATES=('template.scp','temp.scp')

def gh(*args,**kw):
    return subprocess.run(['gh','api',*args],check=True,**kw)

def main():
    releases=json.loads(gh(f'repos/{REPO}/releases?per_page=100',capture_output=True).stdout)
    inbox=[r for r in releases if 'inbox' in ((r.get('tag_name') or '').lower(),(r.get('name') or '').lower())]
    if any(not r['draft'] for r in inbox):
        sys.exit('STOP: the "inbox" release is PUBLISHED, so anyone can download its files. Delete it and save a new one as a draft.')
    if not inbox: sys.exit('No draft release called "inbox" found. See the README.')
    rel=inbox[0]
    assets={a['name']:a['id'] for a in rel['assets']}
    template=next((n for n in assets if n.lower() in TEMPLATES),None)
    if not template: sys.exit('Attach template.scp (or Temp.scp) to the inbox draft.')
    exports=[n for n in assets if n.lower().endswith(('.scp','.scp.zip'))
             and n!=template and not n.startswith('converted-')]
    if not exports: sys.exit('No chart exports in the inbox draft.')
    failed=0
    with tempfile.TemporaryDirectory() as tmp:
        def download(name,path):
            with open(path,'wb') as f:
                gh('-H','Accept: application/octet-stream',f"repos/{REPO}/releases/assets/{assets[name]}",stdout=f)
        tpl=os.path.join(tmp,'template.scp'); download(template,tpl)
        for i,name in enumerate(exports):
            src=os.path.join(tmp,f'in{i}.scp'); dst=os.path.join(tmp,f'out{i}.scp')
            stem=re.sub(r'(\.scp)?(\.zip)?$','',name,flags=re.I)
            result='converted-'+re.sub(r'[^A-Za-z0-9._-]','-',stem)+'.scp'
            try:
                download(name,src); convert.run(src,tpl,dst)
                if result in assets:
                    gh('--method','DELETE',f'repos/{REPO}/releases/assets/{assets.pop(result)}')
                gh('--method','POST','-H','Content-Type: application/zip',
                   f"https://uploads.github.com/repos/{REPO}/releases/{rel['id']}/assets?name={result}",
                   '--input',dst,stdout=subprocess.DEVNULL)
                print('OK',name,'->',result)
            except Exception as e:
                failed+=1; print('FAILED',name,':',type(e).__name__,e)
    if failed: sys.exit(f'{failed} file(s) failed')

if __name__=='__main__': main()
