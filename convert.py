#!/usr/bin/env python3
"""Convert downloaded next-sekai levels (.scp) for Sonolus 0.8.13 with the PJSekai+ engine.

Usage: python3 convert.py export.scp template.scp output.scp
The template is an old-app collection holding exactly one PJSekai+ level.
"""
import sys,json,gzip,hashlib,zipfile,collections
def dec(b): return json.loads(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b)
def run(new,old,out):
    N=zipfile.ZipFile(new); O=zipfile.ZipFile(old)
    files={n:O.read(n) for n in O.namelist() if not n.endswith('/')}
    tmpl_name=[n for n in files if n.startswith('sonolus/levels/') and n.split('/')[-1] not in('info','list')]
    if len(tmpl_name)!=1: raise ValueError('the template must contain exactly one level')
    tmpl=dec(files.pop(tmpl_name[0])); ti=tmpl['item']
    for k in('cover','bgm','preview','data'): files.pop(ti[k]['url'].lstrip('/'),None)
    def loc(s):
        if isinstance(s,str) and s.startswith('##LOCALIZE:'):
            d=json.loads(s[11:]); return d.get('en') or next(iter(d.values()))
        return s
    def convert(d):
        E=d['entities']; by={e['name']:e for e in E if e.get('name')}
        def g(e,k,df=None): return next((i.get('value',i.get('ref')) for i in e['data'] if i['name']==k),df)
        def ent(a,data,name=None):
            e={'archetype':a,'data':[{'name':k,('ref' if isinstance(v,str) else 'value'):v} for k,v in data]}
            if name: e['name']=name
            return e
        res=[ent('Initialization',[]),ent('InputManager',[]),ent('Stage',[])]
        warn=collections.Counter()
        # time scale groups
        groups=[e['name'] for e in E if e['archetype']=='#TIMESCALE_GROUP']
        for gi,gn in enumerate(groups):
            ch=sorted((e for e in E if e['archetype']=='#TIMESCALE_CHANGE' and g(e,'#TIMESCALE_GROUP')==gn),key=lambda e:g(e,'#BEAT'))
            pts=[(g(e,'#BEAT'),g(e,'#TIMESCALE',1)) for e in ch] or [(0,1)]
            data=[('first',f'tsc:{gn}:0'),('length',len(pts))]
            if gi+1<len(groups): data.append(('next',f'tsg:{groups[gi+1]}'))
            res.append(ent('TimeScaleGroup',data,f'tsg:{gn}'))
            for i,(beat,s) in enumerate(pts):
                data=[('#BEAT',beat),('timeScale',s)]
                if i+1<len(pts): data.append(('next',f'tsc:{gn}:{i+1}'))
                res.append(ent('TimeScaleChange',data,f'tsc:{gn}:{i}'))
        if not groups:
            res.append(ent('TimeScaleGroup',[('first','tsc:0:0'),('length',1)],'tsg:0'))
            res.append(ent('TimeScaleChange',[('#BEAT',0),('timeScale',1)],'tsc:0:0'))
        C=[e for e in E if e['archetype']=='Connector']
        incoming={g(c,'tail'):f'con:{i}' for i,c in enumerate(C)}
        outgoing={g(c,'head') for c in C}
        pair={(g(c,'head'),g(c,'tail')):f'con:{i}' for i,c in enumerate(C)}
        DIR={0:0,1:-1,2:1}; EASE={1:0,2:1,3:-1}
        crit=lambda n:'Critical' if n.startswith('Critical') else 'Normal'
        for e in E:
            a=e['archetype']; nm=e.get('name')
            if a in('Initialization','Stage','InputManager','Connector','#TIMESCALE_GROUP','#TIMESCALE_CHANGE'): continue
            if a=='#BPM_CHANGE': res.append(e); continue
            if a=='SimLine': res.append(ent('SimLine',[('a',g(e,'left')),('b',g(e,'right'))])); continue
            if a=='TransientHiddenTickNote':
                c=pair.get((g(e,'attachHead'),g(e,'attachTail')))
                if c: res.append(ent('IgnoredSlideTickNote',[('#BEAT',g(e,'#BEAT')),('attach',c)],nm))
                else: warn['unattached tick']+=1
                continue
            beat=g(e,'#BEAT')
            base=[('#BEAT',beat),('lane',g(e,'lane')),('size',g(e,'size'))]
            tsg=[('timeScaleGroup',f"tsg:{g(e,'#TIMESCALE_GROUP',groups[0] if groups else 0)}")]
            direc=[('direction',DIR.get(g(e,'direction',0),0))]
            if g(e,'direction',0) not in DIR: warn['unknown flick direction']+=1
            K=crit(a); kind=a[len(K):]
            inc=incoming.get(nm)
            if g(e,'isAttached') and kind=='TickNote':
                ah=(g(e,'attachHead'),g(e,'attachTail'))
                if ah in pair: res.append(ent(K+'AttachedSlideTickNote',[('#BEAT',beat),('attach',pair[ah])]+tsg,nm))
                else: warn['unattached tick']+=1
                continue
            if kind=='TapNote': res.append(ent(K+'TapNote',base+tsg,nm))
            elif kind=='FlickNote': res.append(ent(K+'FlickNote',base+direc+tsg,nm))
            elif kind=='TraceNote': res.append(ent(K+'TraceNote',base+tsg,nm))
            elif kind=='TraceFlickNote': res.append(ent(K+'TraceFlickNote',base+direc+tsg,nm))
            elif kind=='HeadTapNote': res.append(ent(K+'SlideStartNote',base+tsg,nm))
            elif kind=='HeadTraceNote': res.append(ent(K+'TraceSlideStartNote',base+tsg,nm))
            elif kind=='TickNote': res.append(ent(K+'SlideTickNote',base+tsg,nm))
            elif kind=='TailReleaseNote' and inc: res.append(ent(K+'SlideEndNote',base+[('slide',inc)]+tsg,nm))
            elif kind=='TailTraceNote' and inc: res.append(ent(K+'TraceSlideEndNote',base+[('slide',inc)]+tsg,nm))
            elif kind=='TailFlickNote' and inc: res.append(ent(K+'SlideEndFlickNote',base+direc+[('slide',inc)]+tsg,nm))
            elif a=='AnchorNote':
                res.append(ent('HiddenSlideTickNote' if inc else 'HiddenSlideStartNote',base+tsg,nm))
            elif a=='DamageNote': res.append(ent('DamageNote',base+tsg,nm))
            else: warn['skipped '+a]+=1
        for i,c in enumerate(C):
            start=g(c,'activeHead'); end=g(c,'activeTail'); head=g(c,'head'); tail=g(c,'tail')
            if not start or not end: warn['skipped guide/inactive connector']+=1; continue
            K='Critical' if g(by[g(c,'segmentHead')],'segmentKind')==2 else 'Normal'
            sa=by[start]['archetype']
            st=1 if 'HeadTrace' in sa else 2 if sa=='AnchorNote' else 0
            res.append(ent(K+'SlideConnector',[('start',start),('end',end),('head',head),('tail',tail),
                  ('ease',EASE.get(g(by[head],'connectorEase',1),0)),('startType',st)],f'con:{i}'))
        names={e['name'] for e in res if e.get('name')}
        dangling=[(e['archetype'],x['name'],x['ref']) for e in res for x in e['data'] if 'ref' in x and x['ref'] not in names]
        return {'bgmOffset':d.get('bgmOffset',0),'entities':res},warn,dangling
    def put(b):
        h=hashlib.sha1(b).hexdigest(); files[f'sonolus/repository/{h}']=b
        return {'hash':h,'url':f'/sonolus/repository/{h}'}
    items=[]
    for n in N.namelist():
        if not n.startswith('sonolus/levels/') or n.split('/')[-1] in('info','list','') : continue
        s=dec(N.read(n))['item']
        if not all(s[k].get('url') for k in('cover','bgm','data')): print('NOT DOWNLOADED, skipped:',s['name']); continue
        d,warn,dang=convert(dec(N.read(s['data']['url'].lstrip('/'))))
        item=dict(ti)
        for u in('useSkin','useBackground','useEffect','useParticle'): item[u]={'useDefault':True}
        item.update(name='conv-'+s['name'],rating=s['rating'],title=loc(s['title']),artists=loc(s['artists']),
                    author=loc(s['author']),tags=[{'title':loc(t['title']).lstrip('#')} for t in s.get('tags',[])])
        for k in('cover','bgm','preview'):
            if s.get(k,{}).get('url'): item[k]=put(N.read(s[k]['url'].lstrip('/')))
        item['data']=put(gzip.compress(json.dumps(d,separators=(',',':')).encode(),mtime=0))
        page=dict(tmpl); page['item']=item; page['description']=''; page['sections']=[]
        files['sonolus/levels/'+item['name']]=json.dumps(page,ensure_ascii=False).encode()
        items.append(item)
        print(item['name'],'entities',len(d['entities']),'warnings',dict(warn),'broken links',dang[:5],len(dang))
        print(collections.Counter(e['archetype'] for e in d['entities']).most_common())
    if not items: raise ValueError('no downloaded levels found in the export')
    L=dec(files['sonolus/levels/list']); L['items']=items; files['sonolus/levels/list']=json.dumps(L,ensure_ascii=False).encode()
    I=dec(files['sonolus/levels/info'])
    for s in I['sections']: s['items']=items[:5]
    files['sonolus/levels/info']=json.dumps(I,ensure_ascii=False).encode()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for n,b in files.items(): z.writestr(n,b)

if __name__=='__main__':
    if len(sys.argv)!=4: sys.exit(__doc__)
    run(*sys.argv[1:])
