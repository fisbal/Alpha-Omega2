"""Verse text for the four translations used by Alpha & Omega (all public domain).
KJV + Darby French: scrollmapper/bible_databases; WEB: npm world-english-bible; LSG 1910: Beblia XML."""
import json, re, xml.etree.ElementTree as ET, functools
R='/home/claude/'
NT=["Matthew","Mark","Luke","John","Acts","Romans","1 Corinthians","2 Corinthians","Galatians","Ephesians","Philippians","Colossians","1 Thessalonians","2 Thessalonians","1 Timothy","2 Timothy","Titus","Philemon","Hebrews","James","1 Peter","2 Peter","1 John","2 John","3 John","Jude","Revelation"]
def num(book): return 40+NT.index(book)
@functools.lru_cache(None)
def _sm(name): return json.load(open(R+'sm/formats/json/%s.json'%name,encoding='utf-8'))['books']
@functools.lru_cache(None)
def _lsg(): return ET.parse(R+'src/LSG1910.xml').getroot()
@functools.lru_cache(None)
def _web(book): return json.load(open(R+'web/node_modules/world-english-bible/json/%s.json'%book.lower().replace(' ',''),encoding='utf-8'))
def clean(t):
    t=t.replace('’',"'").replace('‘',"'").replace(' ',' ').replace(' ',' ')
    return re.sub(r'\s+',' ',t).strip()
SUBSCR=re.compile(r'^(.*\bAmen\.)\s+(The |Written |Unto |To |It was |<).*$')
def kjv(book,ch):
    d={v['verse']:clean(v['text']) for v in _sm('KJV')[num(book)-1]['chapters'][ch-1]['verses']}
    last=max(d); m=SUBSCR.match(d[last])   # drop the KJV subscription printed after the final Amen of a letter
    if m: d[last]=m.group(1)
    return d
def darby(book,ch): return {v['verse']:clean(v['text']) for v in _sm('FreJND')[num(book)-1]['chapters'][ch-1]['verses']}
def lsg(book,ch):
    for b in _lsg().iter('book'):
        if int(b.get('number'))==num(book):
            for c in b.iter('chapter'):
                if int(c.get('number'))==ch: return {int(v.get('number')):clean(v.text or '') for v in c.iter('verse')}
def web(book,ch):
    out={}
    for x in _web(book):
        if x.get('chapterNumber')==ch and 'value' in x and x['type'] in('paragraph text','line text'):
            out[x['verseNumber']]=out.get(x['verseNumber'],'')+x['value']
    return {k:clean(v) for k,v in out.items()}
def chapter(book,ch): return dict(kjv=kjv(book,ch),lsg=lsg(book,ch),web=web(book,ch),darby=darby(book,ch))

ACC=[('Evangile','Évangile'),('Ecriture','Écriture'),('Eglise','Église'),('Eternel','Éternel'),('Egypt','Égypt'),('Etienne','Étienne'),('Ephès','Éphès'),('Ephés','Éphés'),('Esaïe','Ésaïe'),('Elie','Élie'),('Elisée','Élisée'),('Etranger','Étranger'),('Etant','Étant'),('Etes','Êtes'),('Etre','Être'),('Ecoute','Écoute'),('Eprouv','Éprouv'),('Elev','Élev'),('Epître','Épître'),('Epaphr','Épaphr'),('Epoux','Époux'),('Epouse','Épouse'),('Epée','Épée'),('Esaü','Ésaü'),('Etat','État'),('Etoile','Étoile'),('Egal','Égal'),('Eloign','Éloign'),('Eveill','Éveill'),('Evêque','Évêque'),('Elu','Élu'),('Epargn','Épargn'),('Ezéchi','Ézéchi'),('Enée','Énée'),('Eraste','Éraste'),('Etabli','Établi'),('Etends','Étends'),('Eteign','Éteign'),('Ecri','Écri'),('Emeute','Émeute'),('Enoch','Énoch'),('Eden','Éden'),('Elisabeth','Élisabeth'),('Emmaüs','Emmaüs')]
def fix_lsg(t):
    t=re.sub(r'\s*-$','',t).strip()
    for a,b in ACC: t=re.sub(r'\b'+a,b,t)
    t=re.sub(r"\bA (?=[a-zéèàçê])",'À ',t)
    return t
def fix_darby(t):
    t=t.replace('–','—').replace('‏','')
    t=re.sub(r'\s*([:;!?])',r' \1',t)
    return re.sub(r'\s+',' ',t).strip()
def _renumber(book,ch,c):
    # Darby (French) joins 2 Corinthians 13:12-13 into one verse; split it to match the other three.
    if (book,ch)==('2 Corinthians',13) and len(c['darby'])==13:
        d=c['darby']; a,b=d[12].split('. ',1); d[14]=d[13]; d[12]=a+'.'; d[13]=b
def verses(book,ch):
    c=chapter(book,ch); _renumber(book,ch,c); ns=sorted(c['kjv'])
    prob=[k for k in c if sorted(c[k])!=ns]
    out=[dict(n=n,text=c['kjv'][n],text_fr=fix_lsg(c['lsg'].get(n,'')),text2=c['web'].get(n,''),text2_fr=fix_darby(c['darby'].get(n,''))) for n in ns]
    return out,prob
