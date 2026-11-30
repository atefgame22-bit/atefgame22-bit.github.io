import json,html,re
items=json.load(open('/tmp/catalog.json'))
DATE="30 نوفمبر 2026"
E=html.escape
def clean(n):
    n=re.sub(r'\s+',' ',n).strip()
    return n if len(n)<=78 else n[:78].rsplit(' ',1)[0]+'…'
def money(s):
    return s.replace('EGP','').strip()+' جنيه'
def pct(i):
    try:
        p=float(i['prc'].replace('EGP','').replace(',','')); o=float(i['old'].replace('EGP','').replace(',',''))
        return round((o-p)/o*100) if o>p else 0
    except: return 0

TAGS={('phones','pb',''):(['باور بانك','شاحن متنقل','بطارية متنقلة'],['power bank','portable charger','fast charging']),
('phones','chg','wall'):(['شاحن سريع','شاحن حائط','شاحن موبايل'],['fast charger','wall charger','GaN charger']),
('phones','chg','car'):(['شاحن سيارة','شاحن موبايل للعربية','شحن سريع'],['car charger','dual port charger','USB-C PD']),
('phones','chg','cable'):(['كابل شحن','كابل تايب سي','كابل سريع'],['charging cable','USB-C cable','fast charge']),
('phones','aud'):(['سماعة بلوتوث','سماعات لاسلكية','سماعة موبايل'],['bluetooth headphones','wireless headset','earbuds']),
('phones','acc','hold'):(['حامل موبايل','ستاند موبايل','حامل مكتب'],['phone holder','phone stand','desk stand']),
('phones','acc','photo'):(['رينج لايت','إضاءة تصوير','إضاءة سيلفي'],['ring light','selfie light','photography light']),
('phones','pc','mouse'):(['ماوس لاسلكي','ماوس بلوتوث','ماوس قابل للشحن'],['wireless mouse','bluetooth mouse','rechargeable mouse']),
('phones','pc','other'):(['إكسسوارات كمبيوتر','غطاء كاميرا','حماية الخصوصية'],['webcam cover','laptop accessories','privacy']),
('home','kit','tools'):(['أدوات مطبخ','مستلزمات المطبخ','أدوات منزلية'],['kitchen tools','kitchen gadgets','home essentials']),
('home','kit','bottles'):(['زجاجة مياه','قزازة مياه رياضية','بطل مياه'],['water bottle','sports bottle','BPA free']),
('home','led'):(['إضاءة LED','شريط ليد','إضاءة ملونة'],['LED lights','RGB strip','car interior light']),
('home','app'):(['سشوار','مجفف شعر','أجهزة منزلية'],['hair dryer','home appliance','styling']),}
def tg(i):
    k=(i['main'],i['sub'],i['ss']);k2=(i['main'],i['sub'])
    ar,en=TAGS.get(k) or TAGS.get(k2) or (['جوميا مصر'],['Jumia Egypt'])
    return ar,en
def card(i):
    t=clean(i['name']); d=pct(i)
    ar,en=tg(i); alt=t+' - '+ar[0]+' - '+en[0]+' جوميا مصر'
    chips='<p class="tg">'+''.join(f'<span>#{x.replace(" ","_")}</span>' for x in ar[:3]+en[:2])+'</p>'
    img=f'<img src="{E(i["img"])}" alt="{E(alt)}" loading="lazy" referrerpolicy="no-referrer" width="200" height="200">' if i.get('img') else '<div class="ph">🛒</div>'
    dt=E((t+' '+' '.join(ar+en)).lower())
    badge=f'<span class="bd">-{d}%</span>' if d else ''
    old=f'<s class="old">{money(i["old"])}</s>' if d else ''
    return (f'<article class="card" data-t="{dt}">{badge}{img}<h3 dir="auto">{E(t)}</h3>'
            f'{chips}<p class="pr">{money(i["prc"])} {old}</p><p class="rt">⭐ تقييم جوميا: {i["rate"]} ({i["n"]} تقييم)</p>'
            f'<a class="btn" rel="sponsored nofollow noopener" target="_blank" href="{i["link"]}" aria-label="شوف {E(t)} على جوميا">شوف على جوميا</a></article>')
TREE=[
 ('phones','📱 موبايل وإلكترونيات','#2563eb',[
   ('pb','🔋 باور بانك',None),
   ('chg','⚡ الشواحن والكابلات',[('wall','شواحن حائط'),('car','شواحن سيارة'),('cable','كابلات')]),
   ('aud','🎧 سماعات وصوتيات',None),
   ('acc','📲 إكسسوارات الموبايل',[('hold','حوامل موبايل ولابتوب'),('photo','إضاءة وتصوير')]),
   ('pc','💻 إكسسوارات الكمبيوتر',[('mouse','ماوس لاسلكي'),('other','ملحقات أخرى')]),
 ]),
 ('home','🏠 المنزل والمطبخ','#059669',[
   ('kit','🍳 المطبخ والزجاجات',[('tools','أدوات مطبخ'),('bottles','زجاجات مياه')]),
   ('led','💡 إضاءة LED',None),
   ('app','🔌 أجهزة منزلية',None),
 ]),
]
def grid(its): return '<div class="grid">'+''.join(card(i) for i in its)+'</div>'
store='';side=''
for mk,mt,col,subs in TREE:
    mi=[i for i in items if i['main']==mk]
    inner='';sl=''
    for sk,st,ss in subs:
        si=[i for i in mi if i['sub']==sk]
        if not si: continue
        if ss:
            body=''
            for ssk,sst in ss:
                x=[i for i in si if i['ss']==ssk]
                if x: body+=f'<details class="sub2" id="{mk}-{sk}-{ssk}"><summary>{sst} <em>{len(x)}</em></summary>{grid(x)}</details>'
        else: body=grid(si)
        inner+=f'<details class="sub" id="{mk}-{sk}"><summary>{st} <em>{len(si)}</em></summary>{body}</details>'
        sl+=f'<a href="#{mk}-{sk}" data-open="{mk}-{sk}">{st}</a>'
    store+=f'<details class="main" id="{mk}" open style="--c:{col}"><summary>{mt} <em>{len(mi)} منتج</em></summary>{inner}</details>'
    side+=f'<div class="sg"><b style="color:{col}">{mt}</b>{sl}</div>'
deals=sorted([i for i in items if pct(i)>=15],key=lambda i:-pct(i))[:14]
dealhtml=''.join(card(i) for i in deals)
n=len(items)
kw0="شاحن سريع, باور بانك, سماعات بلوتوث, حامل موبايل, ماوس لاسلكي, رينج لايت, أدوات مطبخ, زجاجة مياه, إضاءة LED, عروض جوميا مصر, تخفيضات جوميا, أسعار جوميا"
allk=[];
for i in items:
    a,e=tg(i);allk+=a+e
kw=kw0+', '+', '.join(dict.fromkeys(allk+['سماعة بلوتوث','باور بانك','شاحن سريع','ماوس لاسلكي','جوميا','Jumia Egypt','best price Egypt','Egypt gadgets','mobile accessories','سعر','اسعار','تخفيضات','اوفر','تسوق اونلاين مصر','electronics Egypt']))
page=f'''<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>زاوية جادجت | عروض وأسعار موبايل وإلكترونيات ومنزل من جوميا مصر</title>
<meta name="description" content="زاوية جادجت: {n} منتج مختار من جوميا مصر مقسم لأقسام: باور بانك، شواحن، سماعات، إكسسوارات موبايل وكمبيوتر، أدوات مطبخ وإضاءة، بالأسعار والتخفيضات كما تظهر في جوميا.">
<meta name="keywords" content="{kw}">
<meta property="og:title" content="زاوية جادجت | عروض جوميا مصر"><meta property="og:type" content="website"><meta property="og:locale" content="ar_EG">
<style>
*{{box-sizing:border-box}}html{{scroll-behavior:smooth}}body{{margin:0;font-family:Tahoma,Arial,sans-serif;background:#eef1f6;color:#1f2937;line-height:1.6}}
header{{background:linear-gradient(120deg,#0f172a,#1e3a8a 60%,#7c3aed);color:#fff;padding:16px;text-align:center}}
header h1{{margin:0;font-size:1.8rem}}header h1 span{{color:#fbbf24}}header p{{margin:2px 0 10px;color:#cbd5e1;font-size:.9rem}}
#q{{width:min(560px,92%);padding:10px 16px;border-radius:24px;border:0;font-size:1rem;font-family:inherit}}
.hero{{max-width:1180px;margin:14px auto 0;padding:0 12px;display:grid;grid-template-columns:2fr 1fr 1fr;gap:10px}}
.tile{{border-radius:14px;padding:18px;color:#fff;text-decoration:none;display:flex;flex-direction:column;justify-content:center;min-height:120px}}
.tile b{{font-size:1.25rem}}.tile span{{font-size:.85rem;opacity:.9}}
.t1{{background:linear-gradient(135deg,#f59e0b,#ef4444)}}.t2{{background:linear-gradient(135deg,#2563eb,#06b6d4)}}.t3{{background:linear-gradient(135deg,#059669,#84cc16)}}
.wrap{{max-width:1180px;margin:14px auto;padding:0 12px;display:grid;grid-template-columns:230px 1fr;gap:14px}}
aside{{background:#fff;border-radius:12px;padding:12px;align-self:start;position:sticky;top:8px;box-shadow:0 1px 4px #0002}}
.sg{{margin-bottom:10px}}.sg b{{display:block;margin-bottom:4px}}aside a{{display:block;padding:5px 8px;color:#374151;text-decoration:none;border-radius:6px;font-size:.9rem}}aside a:hover{{background:#f3f4f6}}
main{{min-width:0}}.info{{font-size:.78rem;color:#6b7280;border-top:1px solid #e5e7eb;padding-top:8px}}
h2{{margin:0 0 8px;font-size:1.25rem;border-right:5px solid #f59e0b;padding-right:10px}}
.deals{{background:#fff;border-radius:14px;padding:12px;margin-bottom:14px;box-shadow:0 1px 4px #0002}}
.deals .grid{{display:flex;overflow-x:auto;gap:12px;padding-bottom:8px}}.deals .card{{min-width:200px;max-width:200px}}
.note{{font-size:.8rem;color:#6b7280;margin:0 0 8px}}
details{{background:#fff;border-radius:12px;margin-bottom:10px;box-shadow:0 1px 3px #0002}}
summary{{cursor:pointer;padding:12px 14px;font-weight:bold;list-style:none;display:flex;justify-content:space-between;align-items:center}}
summary::-webkit-details-marker{{display:none}}summary::after{{content:"▾";margin-right:8px;color:#9ca3af;transition:.2s}}details[open]>summary::after{{transform:rotate(180deg)}}
summary em{{margin-right:auto;margin-left:8px;font-style:normal;font-weight:normal;font-size:.8rem;background:#f3f4f6;border-radius:12px;padding:1px 10px;color:#4b5563}}
details.main>summary{{background:var(--c);color:#fff;border-radius:12px;font-size:1.1rem}}details.main>summary em{{background:#fff3;color:#fff}}
details.main[open]>summary{{border-radius:12px 12px 0 0}}
details.sub{{margin:10px;box-shadow:none;border:1px solid #e5e7eb}}details.sub2{{margin:8px 0;box-shadow:none;border:1px dashed #d1d5db;background:#fafafa}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:12px;padding:10px}}
.card{{position:relative;background:#fff;border:1px solid #eef0f3;border-radius:10px;padding:10px;text-align:center;display:flex;flex-direction:column}}
.card img,.ph{{width:100%;height:150px;object-fit:contain;background:#fff;border-radius:6px}}.ph{{display:flex;align-items:center;justify-content:center;font-size:3rem;background:#f3f4f6}}
.card h3{{font-size:.82rem;margin:8px 0 4px;flex:1;font-weight:600}}.pr{{margin:2px 0;font-weight:bold;color:#b45309}}.old{{display:block;color:#9ca3af;font-weight:normal;font-size:.8rem}}.rt{{margin:0 0 8px;font-size:.8rem;color:#555}}
.tg{{margin:2px 0 4px;display:flex;flex-wrap:wrap;gap:3px;justify-content:center}}.tg span{{font-size:.68rem;color:#2563eb;background:#eff6ff;border-radius:8px;padding:0 6px}}.bd{{position:absolute;top:8px;left:8px;background:#dc2626;color:#fff;font-size:.75rem;padding:2px 8px;border-radius:10px;z-index:1}}
.card{{transition:transform .15s,box-shadow .15s}}.card:hover{{transform:translateY(-3px);box-shadow:0 6px 14px #0003}}.btn{{background:linear-gradient(135deg,#f59e0b,#f97316);color:#111;text-decoration:none;padding:8px;border-radius:6px;font-weight:bold;font-size:.88rem}}
.tips{{background:#fff;border-radius:12px;padding:14px;margin-top:14px}}
footer{{background:#0f172a;color:#cbd5e1;text-align:center;font-size:.85rem;padding:22px 16px;margin-top:24px}}footer strong{{color:#fbbf24}}
@media(max-width:800px){{.wrap{{grid-template-columns:1fr}}aside{{position:static}}.hero{{grid-template-columns:1fr 1fr}}.t1{{grid-column:1/3}}.grid{{grid-template-columns:repeat(2,1fr);gap:8px;padding:6px}}.card img{{height:120px}}}}
</style></head><body>
<header><h1>زاوية <span>جادجت</span></h1><p>Zawya Gadget — اختيارات إلكترونيات وموبايل ومنزل من جوميا مصر</p><input id="q" type="search" placeholder="🔎 ابحث عن منتج…" aria-label="بحث"></header>
<div class="hero"><a class="tile t1" href="#deals"><b>🔥 عروض وتخفيضات</b><span>منتجات عليها خصم ظاهر في جوميا</span></a><a class="tile t2" href="#phones"><b>📱 موبايل وإلكترونيات</b><span>باور بانك · شواحن · سماعات</span></a><a class="tile t3" href="#home"><b>🏠 المنزل والمطبخ</b><span>أدوات مطبخ · إضاءة</span></a></div>
<div class="wrap"><aside><div class="sg"><b>🔥 <a href="#deals" style="display:inline;padding:0">عروض وتخفيضات</a></b></div>{side}<div class="info">كل المنتجات من جوميا مصر. الأسعار والتقييمات والتخفيضات كما ظهرت في جوميا بتاريخ {DATE}.</div></aside>
<main>
<section class="deals" id="deals"><h2>🔥 عروض وتخفيضات</h2><p class="note">السعر القديم والنسبة كما تظهر في جوميا بتاريخ {DATE}، وممكن تتغير في أي وقت. السعر النهائي بيظهر في جوميا.</p><div class="grid">{dealhtml}</div></section>
{store}
<p style="text-align:center"><a class="btn" style="padding:10px 20px;display:inline-block" rel="sponsored nofollow noopener" target="_blank" href="https://jforce.jumia.com.eg/s/AxLenmc">تصفح كل عروض جوميا مصر</a></p>
<section class="tips" id="tips"><h2>قبل ما تشتري</h2><ul><li>قارن السعر بين أكتر من بائع على جوميا.</li><li>شوف تقييمات المنتج وعدد اللي قيّموه.</li><li>اتأكد من نوع الفيشة (تايب سي ولا ميكرو) مع جهازك.</li><li>الأسعار والعروض بتتغير، والسعر النهائي بيظهر في جوميا.</li></ul></section>
</main></div>
<footer><p><strong>زاوية جادجت · Zawya Gadget</strong></p><p>إفصاح: هذا الموقع يشارك في برنامج التسويق بالعمولة الخاص بجوميا. لو اشتريت من الروابط ممكن نحصل على عمولة بدون أي تكلفة إضافية عليك. الموقع غير تابع لجوميا.</p><p>#شاحن_سريع #باور_بانك #سماعات_بلوتوث #اكسسوارات_موبايل #عروض_جوميا #جوميا_مصر</p></footer>
<script>
document.querySelectorAll('aside a[data-open]').forEach(function(a){{a.addEventListener('click',function(){{var e=document.getElementById(a.dataset.open);for(;e&&e.tagName!=='BODY';e=e.parentElement){{if(e.tagName==='DETAILS')e.open=true}}}})}});
document.getElementById('q').addEventListener('input',function(){{var v=this.value.trim().toLowerCase();document.querySelectorAll('main .card').forEach(function(c){{c.style.display=(!v||c.dataset.t.indexOf(v)>-1)?'':'none'}});if(v)document.querySelectorAll('main details').forEach(function(d){{d.open=true}})}});
</script>
</body></html>'''
open('/downloads/site/index.html','w').write(page);print(n,len(deals))
