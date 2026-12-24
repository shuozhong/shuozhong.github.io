import json,re,html,sys,pathlib,glob,datetime
SRC='/mnt/project-files/knowledge/claude'
OUT=pathlib.Path(sys.argv[1]);BASE=sys.argv[2]
CHAT='https://www.flowchaintech.com/chat'
LINE=''  # 官方 LINE 網址待 Joan 提供
YT_A='https://www.youtube.com/channel/UCFP__KET4OKoScoBpWenbmA'
YT_B='https://www.youtube.com/channel/UCEfWmoYkVfppsdqfncprA7w'
CO='https://www.flowchaintech.com/'
P=json.load(open(pathlib.Path(__file__).with_name('pages.json'),encoding='utf-8'))
e=html.escape
def sec(t,name):
    m=re.search(r'^## '+re.escape(name)+r'[^\n]*\n([\s\S]*?)(?=^## |\Z)',t,re.M);return m.group(1).strip() if m else ''
def clean(s,keepdot=False):
    out=[]
    for l in s.splitlines():
        l=l.strip()
        if not l or l.startswith('#') or '課程' in l or '換成你的版本' in l or l.startswith('小編先') or l.startswith('來源') or (l.startswith('‧') and not keepdot) or l.startswith('（備選'): continue
        out.append(l)
    return out
def sources(desc,lim):
    S=[];cap=False
    for l in desc.splitlines():
        l=l.strip()
        if l.startswith('來源'):
            cap=True;r=l.split('：',1)[1].strip() if '：' in l else ''
            if r:S.append(r)
            continue
        if cap and l.startswith('‧'):S.append(l.lstrip('‧ ').strip())
        elif cap and l and not l.startswith('‧'):cap=False
    return S
def link(s):
    s=e(s);return re.sub(r'(https?://[^\s）)]+)',r'<a href="\1" rel="nofollow noopener">連結</a>',s)
HEAD='''<!DOCTYPE html><html lang="zh-Hant-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{url}">
<meta property="og:type" content="{ogt}"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:locale" content="zh_TW"><meta property="og:image" content="{BASE}img/og.jpg"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#ECE8DD">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}site.css">{extra}<script async src="https://www.googletagmanager.com/gtag/js?id=G-JEP4HXQTTE"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","G-JEP4HXQTTE");document.addEventListener("click",function(e){{var a=e.target.closest&&e.target.closest("a");if(a&&/flowchaintech|line[.]me|lin[.]ee|youtube[.]com/.test(a.href))gtag("event","outbound_click",{{link_url:a.href,page:location.pathname}})}});</script>
<script type="application/ld+json">{ld}</script></head><body>
<header class="top"><div class="w"><a class="brand" href="{root}">有點<em>說中</em>我</a><nav><a{on1} href="{root}#series">說中系列</a><a href="{root}t/">社畜工具箱</a><a href="{root}games/sort.html">小遊戲</a><a{on2} href="{root}about.html">關於我們</a></nav></div></header>'''
FOOT='''<footer><div class="w"><p><b>有點說中我</b>：日常小事裡，藏著工作卡住的原因。<br><b>我也不知道</b>：小賦講工廠現場的真話。</p>
<p><a href="{yt}">YouTube：有點說中我</a><a href="{root}about.html">關於我們</a><a href="https://www.flowchaintech.com/chat">想詢問</a><a href="{root}privacy.html">隱私說明</a></p><p class="sm">製作：賦產科技 Flow Chain Tech。研究和數字都附來源，查不到的不寫。</p></div></footer></body></html>'''
def head(**k):
    k.setdefault('extra','');k.setdefault('ogt','article');k.setdefault('on1','');k.setdefault('on2','');k['BASE']=BASE;return HEAD.format(**k)
SER={'看懂人':'不是你不行，是還沒找到對的方式','看懂流程':'你看到的問題，不一定是真正的問題','用好 AI':'AI 很強，但它不知道你知道的事'}
SID={'看懂人':'people','看懂流程':'flow','用好 AI':'ai'}
OLD={'腦袋小劇場':'看懂人','卡住的地方':'看懂流程','AI 跟我一起':'用好 AI'}
for _p in P: _p['series']=OLD.get(_p['series'],_p['series'])
(OUT/'k').mkdir(parents=True,exist_ok=True);(OUT/'games').mkdir(exist_ok=True)
cards=[];urls=[BASE,BASE+'about.html',BASE+'games/breakfast.html',BASE+'games/bottleneck.html',BASE+'games/stuck.html',BASE+'games/sort.html',BASE+'links/',BASE+'t/',BASE+'t/weiya-draw.html',BASE+'t/2027-holidays.html']
for p in P:
    if p.get('ep'):
        f=glob.glob(f"{SRC}/{p['ep']}_*_文案.md")[0];t=open(f,encoding='utf-8').read()
        title=[l for l in sec(t,'YouTube 標題').splitlines() if l.strip()][0].strip()
        desc_raw=sec(t,'說明欄');post=sec(t,'YouTube 社群貼文');lim=sec(t,'來源與限制')
        story=clean(desc_raw);know=clean(post,True);S=sources(desc_raw,lim)
        lim_txt=' '.join(l.strip() for l in lim.splitlines() if l.strip())
    else:
        title=p['vtitle'];story=p['story'];know=p.get('know',[]);S=p.get('sources',[]);lim_txt=p.get('limit','')
    url=BASE+'k/'+p['slug']+'.html'
    va=f"https://youtu.be/{p['vid']}" if p.get('vid') and p.get('vdate','9')<=datetime.date.today().isoformat() else (YT_B if p.get('ch')=='b' else YT_A)
    ld=json.dumps({"@context":"https://schema.org","@graph":[{"@type":"Article","headline":p['q'],"description":p['a'],"inLanguage":"zh-TW","url":url,"author":{"@type":"Organization","name":"賦產科技 Flow Chain Tech"},"isPartOf":{"@type":"WebSite","name":"有點說中我","url":BASE}},
        {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"有點說中我","item":BASE},{"@type":"ListItem","position":2,"name":p['series'],"item":BASE+'#'+SID[p['series']]},{"@type":"ListItem","position":3,"name":p['q'],"item":url}]},
        {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in [(p['q'].split('？')[0]+'？',p['a'])]+p['faq']]}]},ensure_ascii=False)
    rel=[x for x in P if x['series']==p['series'] and x['slug']!=p['slug']][:3]
    if len(rel)<3: rel+= [x for x in P if x['slug']!=p['slug'] and x not in rel][:3-len(rel)]
    nxt='<h2>接著看</h2><div class="next">'+''.join(f'<a href="{x["slug"]}.html"><small>{e(x["series"])}</small>{e(x["q"].split("？")[0])}？</a>' for x in rel)+'</div>'
    body=f'''<main class="w art"><p class="crumb"><a href="../">有點說中我</a> ／ <a href="../#{SID[p['series']]}">{e(p['series'])}</a></p><p class="eyebrow">{e(p['series'])}｜{e(SER[p['series']])}</p><h1>{e(p['q'])}</h1>
<div class="answer"><b>簡單說：</b>{e(p['a'])}</div>
<div class="vid"><a href="{va}"{' class="fx"' if p.get('ch')=='b' else ''}><span class="pl">▶</span><span><small>{'我也不知道・小賦' if p.get('ch')=='b' else '有點說中我・1 分鐘影片'}</small>{e(title)}</span></a>{f'<a href="{YT_B or "#"}" class="fx"><span class="pl">▶</span><span><small>我也不知道・工廠版</small>{e(p["fac"])}</span></a>' if p.get('fac') else ''}</div>
<h2>從一件小事開始</h2>{''.join(f'<p>{e(l)}</p>' for l in story)}
{('<h2>多知道一點</h2>'+''.join(f'<p>{e(l)}</p>' for l in know)) if know else ''}
<h2>放到工作上</h2><p>{e(p['work'])}</p>
{f'<a class="game" href="../{p["game"]}"><b>玩玩看：早餐店插單</b><span>1 分鐘小遊戲，插單、排最後、先問一句，哪個最好？</span></a>' if p.get('game') else ''}
<h2>常見問題</h2>{''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in p['faq'])}
<div class="cta"><p>想把這個觀念用到自己的團隊或工廠？</p><a class="btn" href="{CHAT}">跟顧問聊一聊</a>{f'<a class="btn ghost" href="{LINE}">加官方 LINE</a>' if LINE else ''}<a class="btn ghost" href="{CO}">認識賦產科技</a></div>
{nxt}
<h2>來源與限制</h2><ul class="src">{''.join(f'<li>{link(s)}</li>' for s in S)}{f'<li>{link(lim_txt)}</li>' if lim_txt else ''}</ul>
</main>'''
    (OUT/'k'/(p['slug']+'.html')).write_text(head(title=e(p['q'])+'｜有點說中我',desc=e(p['a'][:150]),url=url,root='../',ld=ld,on1=' class="on"')+body+FOOT.format(yt=YT_A,root='../'),encoding='utf-8')
    cards.append((p,title));urls.append(url)
# index
ld=json.dumps({"@context":"https://schema.org","@graph":[{"@type":"WebSite","name":"有點說中我","url":BASE,"inLanguage":"zh-TW","description":"日常小事裡，藏著工作卡住的原因。"},{"@type":"Organization","name":"賦產科技 Flow Chain Tech","url":CO,"sameAs":[YT_A,YT_B]},{"@type":"ItemList","name":"說中系列文章","itemListElement":[{"@type":"ListItem","position":i+1,"url":BASE+'k/'+p['slug']+'.html',"name":p['q']} for i,(p,_) in enumerate(cards)]}]},ensure_ascii=False)
grid=''.join(f'<section id="{SID[s]}"><h3 class="sh">{e(s)}</h3><p class="sm">{e(d)}</p><div class="cards">'+''.join(f'<a class="card" href="k/{p["slug"]}.html"><small>{e(s)}</small><b>{e(p["q"])}</b><span>{e(p["a"][:44])}…</span></a>' for p,_ in cards if p['series']==s)+'</div></section>' for s,d in SER.items() if any(p['series']==s for p,_ in cards))
idx=head(title='有點說中我｜日常小事裡，藏著工作卡住的原因',desc='從早餐店插單、明知會被電還想按、自助餐結帳這些日常小事，看懂工作卡在哪。每篇 1 分鐘看懂，附影片和來源；還有尾牙抽獎機、2027 行事曆等社畜工具箱。',url=BASE,root='',ld=ld,ogt='website')+f'''
<main><div class="hero"><div class="w"><img src="img/px-left.png" alt="" width="225" height="200"><div><h1>日常小事裡，<br><mark>藏著工作卡住的原因。</mark></h1><p>早餐店插單、明知會被電還想按……每篇 1 分鐘看懂，再帶回工作上用。</p></div><img src="img/px-right.png" alt="" width="200" height="188"></div>
<div class="w"><div class="series3"><a class="s1" href="#people"><b>看懂人</b><span>不是你不行，是還沒找到對的方式</span></a><a class="s2" href="#flow"><b>看懂流程</b><span>你看到的問題，不一定是真正的問題</span></a><a class="s3" href="#ai"><b>用好 AI</b><span>AI 很強，但它不知道你知道的事</span></a></div></div><div class="ground"></div></div>
<div class="w"><section class="tools"><h3 class="sh"><a href="t/">社畜工具箱 →</a></h3><p class="sm">上班卡關，先拿工具。免費、免下載、免登入。</p><div class="cards"><a class="card" href="t/weiya-draw.html"><small>#尾牙季</small><b>尾牙抽獎機</b><span>名單貼上就開抽，可投影、有音效。</span></a><a class="card" href="t/2027-holidays.html"><small>#放假攻略</small><b>2027 行事曆＋請假 CP 值排行</b><span>全年月曆一頁看完，春節請 5 休 16。</span></a><a class="card" href="games/sort.html"><small>#益智遊戲</small><b>料架整理</b><span>把零件分類歸位，無限關卡＋每日一題。</span></a><a class="card" href="games/stuck.html"><small>#30秒小遊戲</small><b>哪裡卡住了？</b><span>東西堆在哪就點哪，30 秒你能找到幾個？</span></a><a class="card" href="games/bottleneck.html"><small>#益智遊戲・進階</small><b>瓶頸大師</b><span>調人、用改善卡，讓產量衝上去。12 關＋每日一題。</span></a><a class="card" href="games/breakfast.html"><small>#1分鐘小遊戲</small><b>早餐店插單，你會怎麼接？</b><span>20 份蛋餅插進來，三種做法差多少。</span></a></div></section></div>
<div class="w" id="series">{grid}
<section class="two"><a href="{YT_A}"><small>YouTube 頻道</small><b>有點說中我</b><span>給上班族：生活小事 × 工作卡關</span></a><a href="{YT_B or '#'}"><small>YouTube 頻道</small><b>我也不知道（小賦）</b><span>給工廠、生管、老闆：現場的真話</span></a></section>
<div class="box what"><h2>這是什麼網站？</h2><p>「有點說中我」用一件日常小事，講一個工作會卡住的原因，每篇都有 1 分鐘影片和研究來源。由<a href="{CO}">賦產科技 Flow Chain Tech</a> 製作，我們陪中小企業改善流程、排程與生管。</p></div></div></main>'''+FOOT.format(yt=YT_A,root='')
(OUT/'index.html').write_text(idx,encoding='utf-8')
about=head(title='關於我們｜有點說中我',desc='有點說中我和我也不知道由賦產科技製作，專長精實生產、豐田生產方式與生管系統，協助中小製造業改善流程。',url=BASE+'about.html',root='',ld=json.dumps({"@context":"https://schema.org","@type":"Organization","name":"賦產科技 Flow Chain Tech","url":CO},ensure_ascii=False),ogt='website')+f'''
<main class="w art"><h1>關於我們</h1><p>有點說中我、我也不知道（小賦）兩個頻道，由賦產科技製作。我們平常陪中小型工廠做流程改善：精實生產、豐田生產方式，以及讓排程、進度、庫存看得見的生管系統。</p>
<p>頻道裡的觀念，都是我們在現場常遇到的卡關。如果你的團隊或工廠也卡在類似的地方，歡迎來問。</p>
<div class="cta"><a class="btn" href="{CHAT}">跟顧問聊一聊</a>{f'<a class="btn ghost" href="{LINE}">加官方 LINE</a>' if LINE else ''}<a class="btn ghost" href="{CO}">賦產科技官網</a></div></main>'''+FOOT.format(yt=YT_A,root='')
about=about.replace('<a href="about.html">關於我們','<a class="on" href="about.html">關於我們')
(OUT/'about.html').write_text(about,encoding='utf-8')
(OUT/'privacy.html').write_text(head(title='隱私說明｜有點說中我',desc='本站隱私說明',url=BASE+'privacy.html',root='',ld='{}',ogt='website')+'<main class="w art"><h1>隱私說明</h1><p>本站不收姓名、Email 等個人資料。我們使用 Google Analytics 統計瀏覽人數與來源，只看整體數字。小遊戲的結果只存在你自己的瀏覽器。</p></main>'+FOOT.format(yt=YT_A,root=''),encoding='utf-8')
today=datetime.date.today().isoformat()
(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls)+'</urlset>\n',encoding='utf-8')
(OUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n',encoding='utf-8')
(OUT/'llms.txt').write_text('# 有點說中我\n> 用日常小事解釋工作為什麼會卡住的繁體中文知識站（台灣）。每篇對應一支 1 分鐘 YouTube 影片，附研究來源和職場用法。由賦產科技 Flow Chain Tech 製作，專長精實生產與生管系統。\n\n'+'\n'.join(f'- [{p["q"]}]({BASE}k/{p["slug"]}.html): {p["a"]}' for p,_ in cards)+f'\n- [社畜工具箱]({BASE}t/): 上班族免費小工具\n- [尾牙抽獎機]({BASE}t/weiya-draw.html): 免費線上抽獎，名單貼上就能抽，資料不上傳\n- [2027 行事曆]({BASE}t/2027-holidays.html): 民國 116 年全年月曆，121 天假、9 個連假、0 天補班與請假 CP 值排行\n- [料架整理]({BASE}games/sort.html): 益智遊戲，把混在一起的零件分類歸位，從亂變整齊，無限關卡＋每日一題\n- [哪裡卡住了？]({BASE}games/stuck.html): 30 秒反應小遊戲，看東西堆在哪一站就點哪，學會辨認瓶頸\n- [瓶頸大師]({BASE}games/bottleneck.html): 益智遊戲，調動產線人力找出瓶頸，讓產量達標（12 關＋每日一題）\n- [早餐店插單小遊戲]({BASE}games/breakfast.html): 1 分鐘體驗插單的代價\n- [關於我們]({BASE}about.html)\n',encoding='utf-8')
print(len(cards),'pages')
