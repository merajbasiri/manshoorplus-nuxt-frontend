"""Staging-only human-friendly demo of the grounded course chatbot."""
import secrets

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse

router = APIRouter(tags=["Staging course chatbot preview"])
_ALLOWED_HOSTS = {"manshoorplus-auth-staging.vercel.app", "localhost", "127.0.0.1", "testserver"}

_PAGE = r"""<!doctype html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow,noarchive">
<title>دستیار دوره‌های منشور پلاس | پیش‌نمایش آزمایشی</title>
<style nonce="__NONCE__">
:root{--blue:#2452d9;--red:#e64360;--ink:#132342;--muted:#63728b;--line:#dfe7f3}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;font-family:Tahoma,Arial,sans-serif;color:var(--ink);background:radial-gradient(circle at 90% 3%,#e5edff,transparent 36%),radial-gradient(circle at 4% 98%,#ffe6ec,transparent 32%),#fbfcff}
nav{max-width:960px;margin:auto;padding:28px 20px;display:flex;justify-content:space-between;align-items:center;gap:16px}
.brand{font-weight:900;font-size:25px}.brand b{color:var(--red)}.brand strong{color:var(--blue)}.tag{font-size:12px;border:1px solid #bdd0ff;color:#2c57b5;border-radius:20px;padding:9px 13px;background:#f5f8ff}
main{max-width:860px;margin:10px auto 55px;padding:0 20px}
header{text-align:center;margin:18px 0 28px}header h1{font-size:clamp(24px,4vw,40px);line-height:1.7;margin:0 0 10px}header p{color:var(--muted);line-height:2.1;font-size:14px;max-width:650px;margin:auto}
.shell{border:1px solid var(--line);border-radius:24px;background:#fff;box-shadow:0 24px 70px #13326016;overflow:hidden}
.chat{padding:26px;height:440px;overflow-y:auto;display:flex;flex-direction:column;gap:17px}
.message{max-width:89%;padding:15px 20px;border-radius:20px;line-height:2.1;white-space:pre-wrap;overflow-wrap:anywhere;font-size:14px}
.message.user{align-self:flex-start;background:#edf3ff;color:#173b91;border-bottom-right-radius:5px}
.message.assistant{align-self:flex-end;background:#f7f8fb;border:1px solid #e8ecf2;border-bottom-left-radius:5px}
.sources{display:flex;flex-wrap:wrap;gap:9px;margin:12px 0 0}
.sources a{display:inline-block;background:#fff;border:1px solid #d0dcf2;border-radius:18px;padding:5px 10px;color:#2852ae;text-decoration:none;font-size:12px}
.mode{margin-top:8px;font-size:11px;color:#64738a}
.prompts{padding:12px 22px 4px;display:flex;flex-wrap:wrap;gap:8px}.prompts button{border:1px solid #d7e1f2;border-radius:17px;padding:8px 12px;background:#f9fbff;color:#2c4e88;cursor:pointer;font:inherit;font-size:12px}
form{display:flex;gap:9px;align-items:center;padding:18px 20px 22px}input{flex:1;min-width:0;border:1px solid #cdd9ee;border-radius:13px;padding:15px 16px;font:inherit;color:var(--ink);font-size:15px}
button[type=submit]{border:0;border-radius:13px;background:linear-gradient(120deg,var(--blue),#497eff);color:#fff;font:inherit;font-weight:800;padding:15px 24px;cursor:pointer}
button:focus-visible,input:focus-visible,a:focus-visible{outline:3px solid #86aaff;outline-offset:3px}
button:disabled{opacity:.55;cursor:not-allowed}.footnote{color:#64738a;text-align:center;font-size:12px;line-height:2.2;padding:18px}
@media(max-width:520px){nav{padding:17px}.tag{font-size:10px}.brand{font-size:21px}.chat{height:48vh;padding:15px}.message{max-width:97%;font-size:13px}form{padding:12px;gap:7px}button[type=submit]{padding:14px}input{padding:14px}.prompts{padding:10px 12px}}
</style>
</head>
<body>
<nav><span class="brand"><b>منشور</b> <strong>پلاس</strong></span><span class="tag">نسخه آزمایشی · Staging</span></nav>
<main>
<header>
  <h1>راهنمای هوشمند دوره‌های منشور پلاس</h1>
  <p>از دوره‌ها، سطوح مقدماتی و پیشرفته و دسته‌بندی‌ها بپرسید. پاسخ‌ها از اطلاعات ثبت‌شده در دیتابیس آزمایشی دریافت می‌شوند؛ مدت، شهریه و ظرفیت نامشخص را حدس نمی‌زنیم.</p>
</header>
<section class="shell" aria-label="گفتگو با دستیار">
  <div id="chat" class="chat" role="log" aria-live="polite" aria-relevant="additions">
    <div class="message assistant">سلام! من دستیار فهرست دوره‌های منشور پلاس هستم. درباره پایتون، هوش مصنوعی، فرانت‌اند، اسکرچ یا همه دوره‌ها بپرسید.</div>
  </div>
  <div class="prompts" id="prompts">
    <button type="button" data-q="تمامی دوره ها چی هستند؟">تمامی دوره‌ها</button>
    <button type="button" data-q="دوره پایتون مقدماتی دارید؟">پایتون مقدماتی</button>
    <button type="button" data-q="دوره های ایجنت نویسی و اتوماسیون کدامند؟">ایجنت و اتوماسیون</button>
  </div>
  <form id="ask-form" autocomplete="off">
    <input id="question" name="question" required minlength="3" maxlength="300" aria-label="متن پرسش" placeholder="درباره دوره‌ها بپرسید..." />
    <button id="send" type="submit">ارسال</button>
  </form>
</section>
<div class="footnote">پیش‌نمایش صرفاً به دیتابیس Staging وصل است؛ اطلاعات ثبت‌نام و مکالمه ذخیره نمی‌شود. پاسخ‌های بازیابی‌شده، جایگزین مشاوره قطعی درباره شهریه و تاریخ شروع نیستند.</div>
</main>
<script nonce="__NONCE__">
(() => {
  'use strict';
  const chat = document.getElementById('chat');
  const form = document.getElementById('ask-form');
  const question = document.getElementById('question');
  const send = document.getElementById('send');
  const prompts = document.getElementById('prompts');
  function message(text, role, sources, mode) {
    const bubble = document.createElement('div');
    bubble.className = 'message ' + role;
    const content = document.createElement('div');
    content.textContent = text;
    bubble.appendChild(content);
    if (Array.isArray(sources) && sources.length) {
      const links = document.createElement('div');
      links.className = 'sources';
      for (const s of sources) {
        if (!s || typeof s.url !== 'string' || !/^\/api\/v2\/courses\/[a-z0-9-]+$/.test(s.url)) continue;
        const anchor = document.createElement('a');
        anchor.href = s.url;
        anchor.target = '_blank';
        anchor.rel = 'noopener noreferrer';
        anchor.textContent = String(s.title || 'مشاهده دوره');
        links.appendChild(anchor);
      }
      bubble.appendChild(links);
    }
    if (mode) {
      const info = document.createElement('div');
      info.className = 'mode';
      info.textContent = mode === 'rag_llm' ? 'پاسخ مبتنی بر بازیابی و مدل زبانی' : 'پاسخ مستند از کاتالوگ دوره‌ها';
      bubble.appendChild(info);
    }
    chat.appendChild(bubble);
    chat.scrollTop = chat.scrollHeight;
  }
  async function ask(value) {
    const text = String(value || '').trim();
    if (text.length < 3 || text.length > 300 || send.disabled) return;
    question.value = '';
    message(text, 'user');
    send.disabled = true;
    send.textContent = 'در حال بررسی...';
    try {
      const res = await fetch('/api/v1/chatbot/ask', {
        method: 'POST',
        headers: {'Content-Type': 'application/json', 'Accept': 'application/json'},
        cache: 'no-store',
        body: JSON.stringify({question: text}),
      });
      if (!res.ok) throw new Error('Request failed');
      const body = await res.json();
      if (!body.success || !body.data || typeof body.data.answer !== 'string') throw new Error('Invalid response');
      message(body.data.answer, 'assistant', body.data.sources, body.data.mode);
    } catch {
      message('دریافت پاسخ انجام نشد. لطفاً دوباره تلاش کنید.', 'assistant');
    } finally {
      send.disabled = false;
      send.textContent = 'ارسال';
      question.focus();
    }
  }
  form.addEventListener('submit', e => { e.preventDefault(); void ask(question.value); });
  prompts.addEventListener('click', e => {
    const button = e.target.closest('button[data-q]');
    if (button) void ask(button.dataset.q);
  });
})();
</script>
</body>
</html>"""


@router.get("/preview/chatbot", response_class=HTMLResponse, include_in_schema=False)
def chatbot_preview(request: Request):
    if request.url.hostname not in _ALLOWED_HOSTS:
        raise HTTPException(status_code=404, detail="Not Found")
    nonce = secrets.token_urlsafe(18)
    response = HTMLResponse(_PAGE.replace("__NONCE__", nonce))
    response.headers["Cache-Control"] = "private, no-store, max-age=0"
    response.headers["X-Robots-Tag"] = "noindex, nofollow"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Security-Policy"] = (
        "default-src 'none'; base-uri 'none'; frame-ancestors 'none'; "
        "form-action 'self'; connect-src 'self'; "
        f"script-src 'nonce-{nonce}'; style-src 'nonce-{nonce}'"
    )
    return response
