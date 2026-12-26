import json,html,re
items=[i for i in json.load(open('/tmp/catalog.json')) if not i.get('hold')]
DATE="26 ديسمبر 2026"
E=html.escape
AR=re.compile(r'[\u0600-\u06FF]')
def clean(n,ml=78):
    n=re.sub(r'\s+',' ',n).strip()
    return n if len(n)<=ml else n[:ml].rsplit(' ',1)[0]+'…'
def num(s):
    m=re.search(r'[\d.]+',(s or '').replace(',',''))
    return float(m.group()) if m else 0.0
def money(s):
    return s.replace('EGP','').strip()+' جنيه'
def disc(i):
    p=num(i.get('prc')); o=num(i.get('old'))
    if not o or o<=p: return 0
    m=re.search(r'(\d+)',i.get('disc') or '')
    return int(m.group(1)) if m else 0
KW={
 'pb':['باور بانك','شاحن متنقل','باور بانك 10000','power bank','portable charger'],
 'chg/wall':['شاحن سريع','شاحن حائط','شاحن تايب سي','fast charger','wall charger'],
 'chg/car':['شاحن سيارة','شاحن سيارة سريع','شاحن سيارة usb','car charger','fast car charger'],
 'chg/cable':['كابل شحن','كابل تايب سي','كابل شحن سريع','usb c cable','charging cable'],
 'aud':['سماعات بلوتوث','هيدفون','سماعة لاسلكية','bluetooth headphones','wireless earbuds'],
 'acc/hold':['حامل موبايل','ستاند موبايل','حامل موبايل للسيارة','phone holder','phone stand'],
 'acc/photo':['رينج لايت','إضاءة تصوير','رينج لايت للتصوير','ring light','selfie light'],
 'pc/mouse':['ماوس لاسلكي','ماوس بلوتوث','ماوس للابتوب','wireless mouse','bluetooth mouse'],
 'acc/prot':['حماية شاشة ساعة','كفر ساعة','watch screen protector','smart watch case'],
 'pc/kbd':['كيبورد لاسلكي','كيبورد','wireless keyboard','mini keyboard'],
 'pc/other':['إكسسوارات كمبيوتر','ملحقات لابتوب','laptop accessories','usb hub'],
 'kit/tools':['أدوات مطبخ','أدوات منزلية','مطبخ','kitchen tools','kitchen gadgets'],
 'kit/bottles':['زجاجة مياه','ترمس','زجاجة رياضية','water bottle','sports bottle'],
 'led':['إضاءة LED','لمبات ليد','إضاءة داخلية','led light','led strip'],
 'app':['أجهزة منزلية','أجهزة مطبخ','home appliances','kitchen appliance'],
 'hair/hd':['سيشوار شعر','مجفف شعر','سيشوار بروفيشنال','hair dryer','hair dryer brush'],
 'hair/tr':['ترايمر انف واذن','ماكينة قص شعر','ترايمر رجالي','nose ear trimmer','hair trimmer'],
 'hair/cr':['بلسم شعر','كونديشنر','عناية بالشعر','hair conditioner','hair care'],
 'hair/hs':['مكواة شعر','مصفف شعر','مكواة بروفيشنال','hair straightener','hair styler'],
 'perf':['عطر','برفان','عطر نسائي','perfume','eau de parfum'],
 'skin':['عناية بالبشرة','كريم','سيروم','سكين كير','skincare','face serum'],
 'make':['مكياج','أحمر شفاه','ماسكارا','makeup','lipstick'],
 'bag':['شنطة ظهر','حقيبة ظهر','شنطة مدرسية','backpack','school backpack'],
 'hand':['شنطة يد','شنطة كتف','شنطة نسائية','handbag','shoulder bag'],
 'write':['أقلام','كشكول','نوتبوك','أدوات مدرسية','pens','notebook','stationery'],
 'organ':['تنظيم المكتب','منظم مكتب','ملفات','ستاند','desk organizer','file folder'],
 'calc':['آلة حاسبة','كالكوليتور','calculator'],
}
def kws(i):
    k=i['sub']+('/'+i['ss'] if i.get('ss') else '')
    return KW.get(k) or KW.get(i['sub']) or ['جوميا مصر','jumia egypt']
def card(i):
    t=clean(i['name']); d=disc(i); ks=kws(i)
    ar=[x for x in ks if AR.search(x)]; en=[x for x in ks if not AR.search(x)]
    chips=''.join('<span class="kw">'+E(x)+'</span>' for x in (ar[:2]+en[:1]))
    altt=i['name']+' — '+(ar[0] if ar else '')+' — '+(en[0] if en else '')
    img=('<img src="'+E(i['img'])+'" alt="'+E(altt)+'" title="'+E(altt)+'" loading="lazy" referrerpolicy="no-referrer" width="200" height="200">') if i.get('img') else '<div class="ph">🛒</div>'
    badge=('<span class="bd">-'+str(d)+'%</span>') if d else ''
    old=('<s class="old">'+money(i['old'])+'</s>') if d else ''
    rate=num(i.get('rate')); n=(i.get('n') or '').strip()
    if not (0 < rate <= 5): rt=''
    else:
        n=(''+n) if re.fullmatch(r'\d{1,6}',n or '') else ''
        rt='<p class="rt">⭐ '+('%.1f'%rate)+(' ('+E(n)+' تقييم)' if n else '')+'</p>'
    return ('<article class="card" data-t="'+E(t.lower())+'" data-k="'+E(' '.join(ks).lower())+'">'+badge+img+
            '<h3 dir="auto">'+E(t)+'</h3><p class="pr">'+money(i['prc'])+' '+old+'</p>'+rt+
            '<p class="kws">'+chips+'</p>'+
            '<a class="btn" rel="sponsored nofollow noopener" target="_blank" href="'+E(i['link'])+'" aria-label="شوف '+E(t)+' على جوميا">شوف على جوميا</a></article>')
TREE=[
 ('phones','📱 موبايل وإلكترونيات','#2563eb','موبايلات وإكسسواراتها من جوميا',[
   ('pb','🔋 باور بانك',None),
   ('chg','⚡ الشواحن والكابلات',[('wall','شواحن حائط'),('car','شواحن سيارة'),('cable','كابلات')]),
   ('aud','🎧 سماعات وصوتيات',None),
   ('acc','📲 إكسسوارات الموبايل',[('hold','حوامل موبايل ولابتوب'),('photo','إضاءة وتصوير'),('prot','حمايات وإكسسوارات ساعات')]),
   ('pc','💻 إكسسوارات الكمبيوتر',[('mouse','ماوس لاسلكي'),('kbd','كيبورد'),('other','ملحقات أخرى')]),
 ]),
 ('home','🏠 المنزل والمطبخ','#059669','أدوات منزلية ومطبخ من جوميا',[
   ('kit','🍳 المطبخ والزجاجات',[('tools','أدوات مطبخ'),('bottles','زجاجات مياه')]),
   ('led','💡 إضاءة LED',None),
   ('app','🔌 أجهزة منزلية',None),
 ]),
 ('office','📚 مكتب ومدرسة','#0891b2','أدوات مكتبية ومدرسية من جوميا',[
   ('write','✏️ كتابة وأقلام',None),
   ('organ','🗂️ تنظيم المكتب',None),
   ('calc','🧮 آلات حاسبة',None),
 ]),
 ('care','💄 العناية والجمال','#db2777','عطور ومكياج وعناية بالشعر والبشرة',[
   ('hair','💇 العناية بالشعر',[('hd','سيشوار شعر'),('hs','مكواة ومصفف شعر'),('tr','ترايمر وماكينات قص'),('cr','بلسم وعناية بالشعر')]),
   ('perf','🌸 عطور',None),
   ('skin','🧴 عناية بالبشرة',None),
   ('make','💄 مكياج',None),
 ]),
 ('bags','🎒 الشنط والحقائب','#7c3aed','شنط ظهر وشنط يد ومحافظ',[
   ('bag','🎒 شنط ظهر',None),
   ('hand','👛 شنط يد ومحافظ',None),
 ]),
]
def grid(its): return '<div class="grid">'+''.join(card(i) for i in its)+'</div>'
store='';side='';tiles='';navs=''
for mk,mt,col,md,subs in TREE:
    mi=[i for i in items if i['main']==mk]
    if not mi: continue
    inner='';sl=''
    for sk,st,ss in subs:
        si=[i for i in mi if i['sub']==sk]
        if not si: continue
        if ss:
            body=''
            for ssk,sst in ss:
                x=[i for i in si if i['ss']==ssk]
                if x: body+='<details class="sub2" id="'+mk+'-'+sk+'-'+ssk+'"><summary>'+sst+' <em>'+str(len(x))+'</em></summary>'+grid(x)+'</details>'
        else: body=grid(si)
        inner+='<details class="sub" id="'+mk+'-'+sk+'"><summary>'+st+' <em>'+str(len(si))+'</em></summary>'+body+'</details>'
        sl+='<a href="#'+mk+'-'+sk+'" data-open="'+mk+'-'+sk+'">'+st+'</a>'
    store+='<details class="main" id="'+mk+'" open style="--c:'+col+'"><summary>'+mt+' <em>'+str(len(mi))+' منتج</em></summary>'+inner+'</details>'
    side+='<div class="sg"><b style="color:'+col+'">'+mt+'</b>'+sl+'</div>'
    tiles+='<a class="tile" style="background:linear-gradient(135deg,'+col+',#111827)" href="#'+mk+'"><b>'+mt+'</b><span>'+md+' · '+str(len(mi))+' منتج</span></a>'
    navs+=mt+'، '
deals=sorted([i for i in items if disc(i)>=15],key=lambda i:-disc(i))[:14]
dealhtml=''.join(card(i) for i in deals)
n=len(items)
kwpage="جوميا مصر, عروض جوميا, تخفيضات جوميا, باور بانك, شاحن سريع, سماعات بلوتوث, حامل موبايل, ماوس لاسلكي, أدوات مطبخ, زجاجة مياه, إضاءة LED, سيشوار شعر, مكواة شعر, عطر, مكياج, شنطة ظهر, شنطة يد, jumia egypt, jumia offers, power bank, fast charger, bluetooth headphones, hair dryer, perfume, backpack"
ld={"@context":"https://schema.org","@type":"ItemList","name":"زاوية جادجت - اختيارات من جوميا مصر","numberOfItems":n,
    "itemListElement":[{"@type":"ListItem","position":k+1,"item":{"@type":"Product","name":i['name'],"image":i.get('img',''),
      "url":i.get('link',''),"offers":{"@type":"Offer","price":('%.2f'%num(i['prc'])),"priceCurrency":"EGP","availability":"https://schema.org/InStock"}}}
      for k,i in enumerate(items)]}
ldjson=json.dumps(ld,ensure_ascii=False)
CSS="""*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;font-family:Tahoma,Arial,sans-serif;background:#eef1f6;color:#1f2937;line-height:1.6}
header{background:linear-gradient(120deg,#0f172a,#1e3a8a 60%,#7c3aed);color:#fff;padding:16px;text-align:center}
header h1{margin:0;font-size:1.8rem}header h1 span{color:#fbbf24}header p{margin:2px 0 10px;color:#cbd5e1;font-size:.9rem}
#q{width:min(560px,92%);padding:10px 16px;border-radius:24px;border:0;font-size:1rem;font-family:inherit}
.hero{max-width:1180px;margin:14px auto 0;padding:0 12px;display:grid;grid-template-columns:repeat(auto-fit,minmax(168px,1fr));gap:10px}
.tile{border-radius:14px;padding:18px;color:#fff;text-decoration:none;display:flex;flex-direction:column;justify-content:center;min-height:110px}
.tile b{font-size:1.2rem}.tile span{font-size:.85rem;opacity:.9}
.wrap{max-width:1180px;margin:14px auto;padding:0 12px;display:grid;grid-template-columns:230px 1fr;gap:14px}
aside{background:#fff;border-radius:12px;padding:12px;align-self:start;position:sticky;top:8px;box-shadow:0 1px 4px #0002}
.sg{margin-bottom:10px}.sg b{display:block;margin-bottom:4px}aside a{display:block;padding:5px 8px;color:#374151;text-decoration:none;border-radius:6px;font-size:.9rem}aside a:hover{background:#f3f4f6}
.info{font-size:.78rem;color:#6b7280;border-top:1px solid #e5e7eb;padding-top:8px}
h2{margin:0 0 8px;font-size:1.25rem;border-right:5px solid #f59e0b;padding-right:10px}
.deals{background:#fff;border-radius:14px;padding:12px;margin-bottom:14px;box-shadow:0 1px 4px #0002}
.deals .grid{display:flex;overflow-x:auto;gap:12px;padding-bottom:8px}.deals .card{min-width:200px;max-width:200px}
.note{font-size:.8rem;color:#6b7280;margin:0 0 8px}
details{background:#fff;border-radius:12px;margin-bottom:10px;box-shadow:0 1px 3px #0002}
summary{cursor:pointer;padding:12px 14px;font-weight:bold;list-style:none;display:flex;justify-content:space-between;align-items:center}
summary::-webkit-details-marker{display:none}summary::after{content:"\\25BE";margin-right:8px;color:#9ca3af;transition:.2s}details[open]>summary::after{transform:rotate(180deg)}
summary em{margin-right:auto;margin-left:8px;font-style:normal;font-weight:normal;font-size:.8rem;background:#f3f4f6;border-radius:12px;padding:1px 10px;color:#4b5563}
details.main>summary{background:var(--c);color:#fff;border-radius:12px;font-size:1.1rem}details.main>summary em{background:#fff3;color:#fff}
details.main[open]>summary{border-radius:12px 12px 0 0}
details.sub{margin:10px;box-shadow:none;border:1px solid #e5e7eb}details.sub2{margin:8px 0;box-shadow:none;border:1px dashed #d1d5db;background:#fafafa}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:12px;padding:10px}
.card{position:relative;background:#fff;border:1px solid #eef0f3;border-radius:10px;padding:10px;text-align:center;display:flex;flex-direction:column}
.card img,.ph{width:100%;height:150px;object-fit:contain;background:#fff;border-radius:6px}.ph{display:flex;align-items:center;justify-content:center;font-size:3rem;background:#f3f4f6}
.card h3{font-size:.82rem;margin:8px 0 4px;flex:1;font-weight:600}.pr{margin:2px 0;font-weight:bold;color:#b45309}.old{display:block;color:#9ca3af;font-weight:normal;font-size:.8rem}.rt{margin:0 0 4px;font-size:.8rem;color:#555}
.kws{margin:0 0 8px;display:flex;flex-wrap:wrap;gap:4px;justify-content:center}.kw{font-size:.68rem;background:#f1f5f9;color:#475569;border-radius:8px;padding:1px 6px;direction:rtl}
.bd{position:absolute;top:8px;left:8px;background:#dc2626;color:#fff;font-size:.75rem;padding:2px 8px;border-radius:10px;z-index:1}
.btn{background:#f59e0b;color:#111;text-decoration:none;padding:8px;border-radius:6px;font-weight:bold;font-size:.88rem}
.tips{background:#fff;border-radius:12px;padding:14px;margin-top:14px}
footer{background:#0f172a;color:#cbd5e1;text-align:center;font-size:.85rem;padding:22px 16px;margin-top:24px}footer strong{color:#fbbf24}
@media(max-width:800px){.wrap{grid-template-columns:minmax(0,1fr)}.deals .grid{min-width:0}aside{position:static}.grid{grid-template-columns:repeat(2,1fr);gap:8px;padding:6px}.card img{height:120px}}"""
page=f'''<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>زاوية جادجت | عروض وأسعار موبايل وإلكترونيات ومنزل وعناية من جوميا مصر</title>
<meta name="description" content="زاوية جادجت: {n} منتج مختار من جوميا مصر — موبايل وإلكترونيات، منزل ومطبخ، عناية وجمال، شنط — بالأسعار والتقييمات والتخفيضات كما تظهر في جوميا بتاريخ {DATE}.">
<meta name="keywords" content="{kwpage}">
<meta property="og:title" content="زاوية جادجت | عروض جوميا مصر"><meta property="og:description" content="{n} منتج من جوميا بالأسعار والتخفيضات الحقيقية"><meta property="og:type" content="website"><meta property="og:locale" content="ar_EG">
<script type="application/ld+json">{ldjson}</script>
<style>{CSS}</style></head><body>
<header><h1>زاوية <span>جادجت</span></h1><p>Zawya Gadget — اختيارات موبايل وإلكترونيات ومنزل وعناية من جوميا مصر</p><input id="q" type="search" placeholder="🔎 ابحث عن منتج… (سماعة، باور بانك، سيشوار…)" aria-label="بحث في المنتجات"></header>
<div class="hero"><a class="tile" style="background:linear-gradient(135deg,#f59e0b,#ef4444)" href="#deals"><b>🔥 عروض وتخفيضات</b><span>خصومات ظاهرة في جوميا · {len(deals)} منتج</span></a>{tiles}</div>
<div class="wrap"><aside><div class="sg"><b>🔥 <a href="#deals" style="display:inline;padding:0">عروض وتخفيضات</a></b></div>{side}<div class="info">كل المنتجات من جوميا مصر. الأسعار والتقييمات والتخفيضات كما ظهرت في جوميا بتاريخ {DATE}، والسعر النهائي بيظهر في جوميا.</div></aside>
<main>
<section class="deals" id="deals"><h2>🔥 عروض وتخفيضات</h2><p class="note">السعر القديم والنسبة كما تظهر في جوميا بتاريخ {DATE}، وممكن تتغير في أي وقت.</p><div class="grid">{dealhtml}</div></section>
{store}
<p style="text-align:center"><a class="btn" style="padding:10px 20px;display:inline-block" rel="sponsored nofollow noopener" target="_blank" href="https://jforce.jumia.com.eg/s/AxLenmc">تصفح كل عروض جوميا مصر</a></p>
<section class="tips" id="tips"><h2>قبل ما تشتري</h2><ul><li>قارن السعر بين أكتر من بائع على جوميا.</li><li>شوف تقييمات المنتج وعدد اللي قيّموه.</li><li>اتأكد من نوع الفيشة (تايب سي ولا ميكرو) مع جهازك.</li><li>الأسعار والعروض بتتغير، والسعر النهائي بيظهر في جوميا.</li></ul></section>
</main></div>
<footer><p><strong>زاوية جادجت · Zawya Gadget</strong></p><p>إفصاح: هذا الموقع يشارك في برنامج التسويق بالعمولة الخاص بجوميا. لو اشتريت من الروابط ممكن نحصل على عمولة بدون أي تكلفة إضافية عليك. الموقع غير تابع لجوميا.</p><p>#شاحن_سريع #باور_بانك #سماعات_بلوتوث #سيشوار_شعر #عطر #مكياج #شنطة_ظهر #عروض_جوميا #جوميا_مصر</p></footer>
<script>
document.querySelectorAll('aside a[data-open]').forEach(function(a){{a.addEventListener('click',function(){{var e=document.getElementById(a.dataset.open);for(;e&&e.tagName!=='BODY';e=e.parentElement){{if(e.tagName==='DETAILS')e.open=true}}}})}});
document.getElementById('q').addEventListener('input',function(){{var v=this.value.trim().toLowerCase();document.querySelectorAll('main .card').forEach(function(c){{var h=(c.dataset.t||'')+' '+(c.dataset.k||'');c.style.display=(!v||h.indexOf(v)>-1)?'':'none'}});if(v)document.querySelectorAll('main details').forEach(function(d){{d.open=true}})}});
</script>
</body></html>'''
open('/downloads/site/index.html','w').write(page)
print(n,len(deals),len(page))



















