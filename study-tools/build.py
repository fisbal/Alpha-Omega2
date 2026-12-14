"""Rebuild ao/app/index.html = base/index.html + every commentary/<Book>/<ch>.txt chapter."""
import sys,os,re,json,html
sys.path.insert(0,'/home/claude/tools'); import texts
BASE='/home/claude/base/index.html'; OUT='/home/claude/ao/app/index.html'; CDIR='/home/claude/commentary'
def const(book,ch):
    b=book.upper().replace('1 ','FIRST').replace('2 ','SECOND').replace('3 ','THIRD').replace(' ','')
    return f'{b}{ch}'
def parse(path):
    d={'notes':{}}; cur=None
    for line in open(path,encoding='utf-8').read().split('\n'):
        if line.startswith('@'):
            head=line[1:]; tags=[]
            if '|' in head: head,tg=head.split('|',1); tags=[x.strip() for x in tg.split(';;') if x.strip()]
            head=head.strip(); key=head.endswith('*'); head=head.rstrip('* ').strip()
            if head in('intro','intro_fr'): cur=[head,[]]; d[head]=cur[1]
            else: n=int(head); cur=[n,[]]; d['notes'][n]=dict(tags=tags,key=key,lines=cur[1])
        elif cur is not None and line.strip(): cur[1].append(line.strip())
    return d
def chapter(book,ch):
    d=parse(f'{CDIR}/{book}/{ch}.txt'); vs,prob=texts.verses(book,ch)
    assert not prob,(book,ch,'verse-count mismatch',prob)
    assert sorted(d['notes'])==[v['n'] for v in vs],(book,ch,'notes do not match verses',sorted(set(v['n'] for v in vs)^set(d['notes'])))
    out=[]
    for v in vs:
        assert all(v[k] for k in('text','text_fr','text2','text2_fr')),(book,ch,v['n'],'empty text')
        nt=d['notes'][v['n']]; assert nt['lines'],(book,ch,v['n'],'empty note')
        o=dict(v); o['tags']=nt['tags']
        if nt['key']: o['key']=True
        o['note']=''.join('<p>%s</p>'%l for l in nt['lines']); out.append(o)
    return {'intro':' '.join(d['intro']),'intro_fr':' '.join(d['intro_fr']),'verses':out}
def main():
    s=open(BASE,encoding='utf-8').read(); blocks=[];reg=[];ready={}
    for book in texts.NT:
        p=f'{CDIR}/{book}'
        if not os.path.isdir(p): continue
        for ch in sorted(int(f[:-4]) for f in os.listdir(p) if f.endswith('.txt')):
            c=chapter(book,ch); name=const(book,ch)
            js=json.dumps(c,ensure_ascii=False).replace('</','<\\/')
            blocks.append(f'const {name} = {js};\n'); reg.append(f'"{book}-{ch}":{name}'); ready.setdefault(book,[]).append(ch)
            print(book,ch,len(c['verses']),'verses',sum(len(v['note'].split()) for v in c['verses']),'words')
    # fix: Matthew 13:43 had an empty Louis Segond text
    old='{n:43,key:true,text:"Then shall the righteous shine forth as the sun in the kingdom of their Father. Who hath ears to hear, let him hear.",text_fr:""'
    if old in s: s=s.replace(old,old[:-1]+texts.fix_lsg(texts.lsg('Matthew',13)[43]).replace('"','\\"')+'"')
    # fix: long tags ran past the edge of the note box on phones
    css='color:var(--ink-soft);\n  white-space:nowrap;\n}'; assert s.count(css)==1
    s=s.replace(css,'color:var(--ink-soft);\n  white-space:normal;max-width:100%;line-height:1.35;\n}')
    a='const COMMENTARY = {'; assert s.count(a)==1
    s=s.replace(a,''.join(blocks)+a+','.join(reg)+',')
    m=re.search(r'\nconst READY = \{.*?\};\n',s); r=m.group(0)
    add=''.join(', "%s": [%s]'%(b,','.join(map(str,c))) for b,c in ready.items())
    s=s.replace(r,r.replace(' };\n',add+' };\n'))
    open(OUT,'w',encoding='utf-8').write(s); print('written',len(s))
main()
