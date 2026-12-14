import asyncio, json, sys
from playwright.async_api import async_playwright
NEW=sys.argv[1:]  # e.g. "1 Corinthians-1"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':412,'height':900}); errs=[]
        pg.on('pageerror',lambda e:errs.append('PAGEERROR '+str(e)))
        pg.on('console',lambda m:errs.append('CONSOLE '+m.text) if m.type=='error' and 'net::' not in m.text and 'Failed to load resource' not in m.text else None)
        await pg.goto('file:///home/claude/ao/app/index.html',wait_until='domcontentloaded'); await pg.wait_for_timeout(800)
        res=await pg.evaluate('''()=>{const out={chapters:0,verses:0,bad:[],books:{}};
          for(const book in READY){out.books[book]=READY[book].length;for(const ch of READY[book]){const d=COMMENTARY[book+"-"+ch];
            if(!d){out.bad.push(book+" "+ch+" missing");continue}
            openChapter(book,ch);const n=document.querySelectorAll("#chapterBody .verse").length;out.chapters++;out.verses+=d.verses.length;
            if(n!==d.verses.length)out.bad.push(book+" "+ch+" rendered "+n+"/"+d.verses.length);
            if(!d.intro||!d.intro_fr)out.bad.push(book+" "+ch+" intro");
            d.verses.forEach((v,i)=>{if(v.n!==i+1)out.bad.push(book+" "+ch+" numbering "+v.n);
              for(const f of ["text","text_fr","text2","text2_fr","note"])if(!v[f]||!String(v[f]).trim())out.bad.push(book+" "+ch+":"+v.n+" empty "+f)});}}
          for(const g of GROUPS)for(const bk of g.books)if(READY[bk.id]&&READY[bk.id].some(c=>c>bk.ch))out.bad.push(bk.id+" chapter beyond book");
          return out}''')
        print(json.dumps(res['books'])); print('chapters',res['chapters'],'verses',res['verses'],'bad',len(res['bad']),res['bad'][:15])
        for key in NEW:
            book,ch=key.rsplit('-',1)
            r=await pg.evaluate('''([book,ch])=>{const o={};const g=()=>document.querySelector("#chapterBody .verse .vtext").textContent.slice(0,60);
              if(currentLang!=="en")toggleLang(); if(currentVersion!=="trad")toggleVersion();
              openChapter(book,+ch);o.kjv=g();toggleVersion();o.web=g();toggleLang();o.darby=g();toggleVersion();o.lsg=g();o.title=document.getElementById("chapTitle").textContent;toggleLang();
              toggleVerse(1);o.note=document.querySelector("#chapterBody .verse .note").textContent.trim().slice(0,70);o.tags=document.querySelectorAll("#chapterBody .tag").length;return o}''',[book,ch])
            print(key,json.dumps(r,ensure_ascii=False))
        if NEW:
            book,ch=NEW[0].rsplit('-',1)
            await pg.evaluate('([b,c])=>{openChapter(b,+c);toggleVerse(2)}',[book,ch]); await pg.wait_for_timeout(700)
            await pg.screenshot(path='/home/claude/shot_chapter.jpg',type='jpeg',quality=70)
            await pg.evaluate('([b])=>{openBook(b)}',[book]); await pg.wait_for_timeout(500); await pg.screenshot(path='/home/claude/shot_book.jpg',type='jpeg',quality=70)
            await pg.evaluate('()=>{goTo("library")}'); await pg.wait_for_timeout(400)
        # other screens still work
        for fn in ['goTo("home")','goTo("library")','openEssay(0)','goTo("evidence")']:
            try: await pg.evaluate(fn)
            except Exception as e: errs.append('NAV '+fn+' '+str(e)[:120])
        print('errors',len(errs),errs[:8]); await b.close()
asyncio.run(main())
