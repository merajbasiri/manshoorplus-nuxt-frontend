"""Staging-only, API-driven blog preview. Never mounted on the production domain.

This preview is intentionally separate from the private Nuxt frontend project.
All displayed content is fetched from the existing published CMS API; there are
no hard-coded blog entries inside the HTML or JavaScript.
"""
import secrets

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse

router = APIRouter(tags=["Staging blog preview"])

_ALLOWED_HOSTS = {"manshoorplus-auth-staging.vercel.app", "localhost", "127.0.0.1", "testserver"}

_PAGE = r"""<!doctype html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow,noarchive">
<meta name="theme-color" content="#101b38">
<title>پیش‌نمایش بلاگ منشور پلاس | محیط آزمایشی</title>
<style nonce="__NONCE__">
:root{color-scheme:light;--ink:#122143;--muted:#69758a;--blue:#2452db;--red:#ee425d;--line:#e7ebf2;--soft:#f6f8fc}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;font-family:Tahoma,Arial,sans-serif;color:var(--ink);background:#fbfcff}
a{color:inherit;text-decoration:none}button{font:inherit;cursor:pointer}a:focus-visible,button:focus-visible{outline:3px solid #6daaff;outline-offset:4px}
.top{background:#0f1e3e;color:#fff;padding:10px max(22px,calc((100vw - 1180px)/2));display:flex;justify-content:space-between;gap:12px;align-items:center;font-size:12px}
.top span{opacity:.85}.top b{color:#9dbdff;font-weight:700}.nav{max-width:1180px;margin:auto;display:flex;align-items:center;justify-content:space-between;padding:23px 22px}
.logo{display:flex;align-items:center;gap:11px;font-size:22px;font-weight:800}.mark{width:37px;height:37px;border-radius:12px;background:linear-gradient(135deg,var(--red),var(--blue));transform:rotate(-8deg);box-shadow:0 8px 24px #193e9e36}
.nav-note{color:var(--muted);font-size:12px}
.hero{max-width:1180px;margin:20px auto 60px;padding:55px 42px 64px;border-radius:28px;background:radial-gradient(circle at 13% 12%,#4256aa 0,transparent 38%),linear-gradient(125deg,#0d1b3e,#122b6e 60%,#14377c);color:#fff;position:relative;overflow:hidden}
.hero:after{content:"";position:absolute;left:-70px;bottom:-125px;width:340px;height:340px;border-radius:50%;border:45px solid #ffffff0c;pointer-events:none}.eyebrow{font-size:12px;font-weight:700;letter-spacing:.08em;color:#b9cbff}
.hero h1{font-size:clamp(32px,5vw,62px);line-height:1.45;margin:10px 0 16px;max-width:760px;font-weight:900}.hero p{font-size:16px;line-height:2.1;color:#cbd8f5;max-width:780px;margin:0}
.hero strong{color:#fff}.container{max-width:1180px;margin:0 auto;padding:0 22px 100px}.heading{display:flex;align-items:end;justify-content:space-between;gap:20px;margin-bottom:27px}
.heading h2{font-size:30px;margin:4px 0}.heading p{color:var(--muted);margin:10px 0 0;font-size:14px}.pill{font-size:12px;border:1px solid #d9e5ff;padding:9px 13px;border-radius:100px;background:#edf3ff;color:#2252bb}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}.card{border-radius:22px;overflow:hidden;border:1px solid var(--line);background:#fff;box-shadow:0 14px 45px #0f1b380a;transition:transform .2s,box-shadow .2s;min-width:0}.card:hover{transform:translateY(-5px);box-shadow:0 24px 45px #0f1b3820}
.poster{height:245px;position:relative;display:flex;justify-content:center;align-items:center;overflow:hidden;color:white}.poster:before,.poster:after{content:"";position:absolute;border:24px solid #ffffff18;border-radius:50%}.poster:before{width:240px;height:240px;top:-120px;right:-90px}.poster:after{width:220px;height:220px;bottom:-130px;left:-65px}
.poster.ai{background:linear-gradient(125deg,#142f79,#3264f5)}.poster.python{background:linear-gradient(125deg,#9a1c43,#ef5b72)}.poster-icon{font-size:82px;z-index:1;filter:drop-shadow(0 10px 14px #12234852)}.image-tag{position:absolute;right:20px;top:20px;background:#ffffffec;color:#17346b;border-radius:60px;padding:8px 13px;font-size:12px;font-weight:700}
.content{padding:26px}.meta{display:flex;gap:12px;align-items:center;color:#788399;font-size:12px}.dot{width:4px;height:4px;background:#bbc6d5;border-radius:50%}
.card h3{font-size:23px;line-height:1.65;margin:16px 0 10px}.card p{font-size:14px;color:var(--muted);line-height:2.1;margin:0 0 20px;min-height:61px}.read{color:#2159d9;font-weight:700;font-size:14px;display:inline-flex;align-items:center;gap:8px}
.back{background:#fff;border:1px solid #dfe5f1;border-radius:12px;padding:12px 18px;color:#204caf;margin-bottom:25px;display:inline-block}.article{max-width:880px;margin:auto;background:#fff;border:1px solid var(--line);padding:clamp(24px,5vw,60px);border-radius:26px;box-shadow:0 12px 45px #0f1b380a}
.article h1{font-size:clamp(29px,4vw,45px);line-height:1.6;margin:20px 0}.article .lead{font-size:17px;line-height:2.1;color:#5c6780}.article .body{font-size:16px;line-height:2.5;color:#273755;white-space:pre-line;border-top:1px solid var(--line);padding-top:30px;margin-top:30px}
.state{padding:32px 26px;background:#fff;border:1px dashed #cbd6e8;border-radius:16px;color:#5d6c87;line-height:2;text-align:center}.retry{border:0;border-radius:10px;background:#2253d0;color:#fff;padding:10px 22px;margin-right:10px}.footer{border-top:1px solid var(--line);padding:26px 20px;text-align:center;font-size:12px;color:var(--muted)}
@media(max-width:740px){.grid{grid-template-columns:1fr}.hero{border-radius:0;margin:0 0 42px;padding:45px 22px 56px}.heading{align-items:start;flex-direction:column}.nav{padding:18px 20px}.nav-note{display:none}.top{padding:11px 18px}.poster{height:210px}.card h3{font-size:21px}.container{padding-bottom:60px}}
.blog-filters{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;background:#fff;border:1px solid var(--line);padding:22px;border-radius:18px;margin-bottom:23px;align-items:end}
.blog-filters label{font-size:13px;color:#41577f;font-weight:700;display:flex;flex-direction:column;gap:8px}
.blog-filters select,.blog-filters input{width:100%;background:#fafcff;border:1px solid #d3dceb;border-radius:11px;padding:12px;color:var(--ink);font:inherit;min-width:0}
.blog-filters .retry{margin:0}.result-count{color:#69758a;font-size:13px;padding-bottom:15px}
.blog-pagination{display:flex;justify-content:center;align-items:center;gap:12px;margin-top:25px}
.blog-pagination button{background:white;color:#2452db;border:1px solid #ced8eb;padding:10px 18px;border-radius:11px}
.blog-pagination button:disabled{opacity:.45;cursor:not-allowed}
@media(max-width:850px){.blog-filters{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:540px){.blog-filters{grid-template-columns:1fr}}
</style>
</head>
<body>
<div class="top"><span>محیط آزمایشی (Staging) — این محتوا روی سایت اصلی منتشر نشده است</span><b>LIVE CMS API</b></div>
<nav class="nav"><a class="logo" href="/preview/blog"><span class="mark" aria-hidden="true"></span> منشور <span style="color:#2358dd">پلاس</span></a><span class="nav-note">پیش‌نمایش اتصال بلاگ به FastAPI + Neon</span></nav>
<header class="hero"><div class="eyebrow">MANSHOOR PLUS · KNOWLEDGE HUB</div><h1>آموختن، آغاز ساختن آینده است.</h1><p>دو مقاله آزمایشی از دیتابیس زنده Staging خوانده می‌شوند. عنوان، متن، تصویر، تاریخ، سئو و جزئیات از API مدیریت محتوا دریافت می‌شوند.</p></header>
<main class="container"><div id="listing"><div class="heading"><div><span class="eyebrow" style="color:#2a60ca">بلاگ منشور پلاس</span><h2>آخرین مقالات</h2><p>نمونه اتصال واقعی API به رابط کاربری</p></div><span class="pill">آزمایشی · داده ماک</span></div><div class="blog-filters" role="search" aria-label="فیلتر بلاگ">
<label>جست‌وجو<input id="blog-q" type="search" maxlength="100" placeholder="موضوع یا نام مقاله"></label>
<label>دسته‌بندی<select id="blog-category"><option value="">همه دسته‌ها</option></select></label>
<label>برچسب<select id="blog-tag"><option value="">همه برچسب‌ها</option></select></label>
<label>مرتب‌سازی<select id="blog-sort"><option value="default">ترتیب پیش‌فرض</option><option value="newest">جدیدترین</option><option value="oldest">قدیمی‌ترین</option><option value="title_asc">عنوان الفبایی</option><option value="title_desc">عنوان معکوس</option></select></label>
<label>نمایش<select id="blog-featured"><option value="all">همه مقالات</option><option value="yes">فقط ویژه</option><option value="no">غیرویژه</option></select></label>
<button id="blog-reset" type="button" class="retry">حذف فیلترها</button>
</div><div id="blog-result-count" class="result-count" aria-live="polite"></div>
<section id="articles" class="grid" aria-live="polite"><p class="state">در حال دریافت مقالات از API...</p></section><div id="blog-pagination" class="blog-pagination"></div></div>
<div id="detail" hidden><a href="/preview/blog" class="back">بازگشت به همه مقالات</a><article id="article" class="article" aria-live="polite"><p class="state">در حال دریافت مقاله...</p></article></div></main>
<footer class="footer">Manshoor Plus CMS Preview — فقط محیط آزمایشی · بدون تغییر در manshoorplus.com</footer>
<script nonce="__NONCE__">
(function(){
'use strict';
var endpoint='/api/v1/articles', root=document.getElementById('articles'), listing=document.getElementById('listing');
var detail=document.getElementById('detail'), article=document.getElementById('article');
var slug=new URLSearchParams(location.search).get('slug');
var demoSlugs=new Set(['ai-beginners-guide-demo','python-for-beginners-demo']);
function el(tag,cl,text){var x=document.createElement(tag);if(cl)x.className=cl;if(text!==undefined)x.textContent=text;return x;}
function niceDate(v){if(!v)return 'بدون تاریخ';try{return new Intl.DateTimeFormat('fa-IR',{year:'numeric',month:'long',day:'numeric'}).format(new Date(v));}catch(e){return 'بدون تاریخ';}}
function safeSlug(v){return /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(v);}
async function get(url){var r=await fetch(url,{headers:{Accept:'application/json'},credentials:'omit'});if(!r.ok)throw new Error('HTTP '+r.status);return r.json();}
function state(target,message,failed,retry){target.replaceChildren();var box=el('p','state',message);if(failed){var btn=el('button','retry','تلاش دوباره');btn.onclick=retry;box.append(' ',btn);}target.append(box);}
function card(item,i){
 var a=el('a','card');a.href='/preview/blog?slug='+encodeURIComponent(item.slug);
 var visual=el('div','poster '+(i%2===0?'ai':'python'));
 var symbol=el('span','poster-icon',i%2===0?'✦':'{ }');
 visual.append(symbol,el('span','image-tag','مقاله آزمایشی'));
 var body=el('div','content'),meta=el('div','meta');
 meta.append(el('span','',niceDate(item.published_at)),el('span','dot'),el('span','','بلاگ منشور پلاس'));
 body.append(meta,el('h3','',item.title),el('p','',item.excerpt),el('span','read','مطالعه مقاله ←'));
 if(item.cover_image){var img=el('img');img.src=item.cover_image;img.alt=item.title;img.loading='lazy';img.style.cssText='position:absolute;width:100%;height:100%;object-fit:cover;inset:0';visual.replaceChildren(img,el('span','image-tag','مقاله آزمایشی'));}
 a.append(visual,body);return a;
}
var q=document.getElementById('blog-q'),cat=document.getElementById('blog-category');
var tag=document.getElementById('blog-tag'),sort=document.getElementById('blog-sort');
var featured=document.getElementById('blog-featured'),reset=document.getElementById('blog-reset');
var resultCount=document.getElementById('blog-result-count'),pager=document.getElementById('blog-pagination');
var currentPage=1,pageSize=6,fetchGeneration=0;
function params(){var p=new URLSearchParams({locale:'fa',page:String(currentPage),per_page:String(pageSize),sort:sort.value});
 if(q.value.trim())p.set('search',q.value.trim());if(cat.value)p.set('category',cat.value);if(tag.value)p.set('tag',tag.value);
 if(featured.value!=='all')p.set('featured',featured.value==='yes'?'true':'false');return p;}
async function facets(){
 try{
 var x=await get(endpoint+'/filters?locale=fa');
 function appendOptions(select,items){items.forEach(function(value){var option=el('option','',value);option.value=value;select.append(option);});}
 appendOptions(cat,(x.data.categories||[]).map(function(item){return item.name;}));appendOptions(tag,(x.data.tags||[]).map(function(item){return item.name;}));
 }catch(e){/* Filters remain usable as free-text and sorting even if facets fail. */}
}
function pageButtons(total){
 pager.replaceChildren();var totalPages=Math.ceil(total/pageSize);
 if(totalPages<=1)return;
 var prev=el('button','','صفحه قبل');prev.disabled=currentPage<=1;prev.onclick=function(){currentPage--;list();};
 var next=el('button','','صفحه بعد');next.disabled=currentPage>=totalPages;next.onclick=function(){currentPage++;list();};
 pager.append(prev,el('span','',String(currentPage)+' از '+String(totalPages)),next);
}
async function list(){
 var requestId=++fetchGeneration;
 state(root,'در حال دریافت مقالات از API...',false);
 try{
  var data=await get(endpoint+'?'+params().toString());
  if(requestId!==fetchGeneration)return;
  root.replaceChildren();
  var demos=data.data.filter(function(x){return demoSlugs.has(x.slug);});
  resultCount.textContent=String(demos.length)+' مقاله آزمایشی با فیلتر انتخاب‌شده یافت شد';
  if(!demos.length){state(root,'مقاله‌ای مطابق فیلتر انتخاب‌شده یافت نشد.',false);pager.replaceChildren();return;}
  demos.forEach(function(item,i){root.append(card(item,i));});pageButtons(data.meta.total);
 }catch(e){if(requestId!==fetchGeneration)return;resultCount.textContent='';pager.replaceChildren();state(root,'دریافت بلاگ‌ها با خطا روبه‌رو شد.',true,list);}
}
function change(){currentPage=1;list();}
var searchTimeout=null;q.addEventListener('input',function(){clearTimeout(searchTimeout);searchTimeout=setTimeout(change,300);});
[cat,tag,sort,featured].forEach(function(x){x.addEventListener('change',change);});
reset.addEventListener('click',function(){q.value='';cat.value='';tag.value='';sort.value='default';featured.value='all';change();});

async function show(){
 if(!safeSlug(slug)){state(article,'شناسه مقاله معتبر نیست.',false);return;}
 try{
  var x=await get(endpoint+'/'+encodeURIComponent(slug)+'?locale=fa');
  if(!x.data||!demoSlugs.has(x.data.slug)){state(article,'این صفحه فقط برای محتوای آزمایشی در نظر گرفته شده است.',false);return;}
  var d=x.data;article.replaceChildren();
  var meta=el('div','meta');meta.append(el('span','',niceDate(d.published_at)),el('span','dot'),el('span','','مطالعه آموزشی'));
  if(d.reading_time!==null)meta.append(el('span','dot'),el('span','',String(d.reading_time)+' دقیقه مطالعه'));
  article.append(el('span','pill','مقاله آزمایشی'),el('h1','',d.title),meta,el('p','lead',d.excerpt));
  if(d.cover_image){var img=el('img');img.src=d.cover_image;img.alt=d.image_alt||d.title;img.style.cssText='width:100%;border-radius:18px;margin-top:20px';article.append(img);}
  article.append(el('div','body',d.body));
  if(d.tags&&d.tags.length){var tags=el('div','meta');tags.style.marginTop='20px';d.tags.forEach(function(t){tags.append(el('span','pill',t.name));});article.append(tags);}
  var related=(d.related_articles||[]).filter(function(item){return demoSlugs.has(item.slug);});
  if(related.length){var section=el('section');section.append(el('h2','','مقالات دیگر'));
    related.forEach(function(item){var a=el('a','back',item.title+' ←');a.href='/preview/blog?slug='+encodeURIComponent(item.slug);section.append(a);});
    article.append(section);}
  document.title=(d.seo_title||d.title)+' | پیش‌نمایش منشور پلاس';
 }catch(e){state(article,'نمایش مقاله با مشکل مواجه شد.',true,show);}
}
if(slug){listing.hidden=true;detail.hidden=false;show();}else{facets();list();}
})();
</script>
</body></html>"""


@router.get("/preview/blog", response_class=HTMLResponse, include_in_schema=False)
def staging_blog_preview(request: Request):
    host = request.url.hostname
    if host not in _ALLOWED_HOSTS:
        raise HTTPException(status_code=404, detail="Preview is not available on this host")
    nonce = secrets.token_urlsafe(20)
    html = _PAGE.replace("__NONCE__", nonce)
    response = HTMLResponse(content=html)
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["X-Robots-Tag"] = "noindex, nofollow, noarchive"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = (
        "default-src 'none'; "
        + "style-src 'nonce-" + nonce + "'; "
        + "script-src 'nonce-" + nonce + "'; "
        + "connect-src 'self'; "
        + "img-src 'self' data: https:; "
        + "base-uri 'none'; frame-ancestors 'none'; form-action 'none'"
    )
    return response
