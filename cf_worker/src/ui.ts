/**
 * HirePath AI™ — Phase 2 Free Cloudflare Workers Frontend UI
 * Zero-cost client-side PDF/DOCX extraction (pdf.js + mammoth.js)
 * Zero-cost client-side Vector PDF export (@media print) & Word export (.doc)
 */

export const APP_HTML = `<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>HirePath AI™ — استوديو السيرة الذاتية (Cloudflare Free Edition)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet" />
  <script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/mammoth/1.8.0/mammoth.browser.min.js"></script>
  <style>
    :root {
      --bg:#060c1a; --card:#0f172a; --card2:#131f38; --border:#1e293b;
      --text:#e2e8f0; --muted:#94a3b8; --accent:#38bdf8; --accent2:#2563eb;
      --ok:#10b981; --warn:#f59e0b; --danger:#ef4444;
    }
    *{box-sizing:border-box}
    body{margin:0;font-family:'Cairo','Inter',system-ui,sans-serif;background:radial-gradient(circle at top,#0f2347 0%,var(--bg) 52%);color:var(--text);min-height:100vh}
    .topbar{position:sticky;top:0;z-index:20;background:rgba(6,12,26,.9);backdrop-filter:blur(12px);border-bottom:1px solid var(--border);padding:12px 20px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
    .brand{display:flex;align-items:center;gap:10px;font-weight:800;font-size:18px;color:#fff}
    .brand .badge{background:rgba(16,185,129,.15);color:#6ee7b7;border:1px solid rgba(16,185,129,.35);padding:2px 10px;border-radius:999px;font-size:11px;font-weight:700}
    .actions{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
    .btn{border:1px solid var(--border);background:#17223b;color:#fff;padding:8px 14px;border-radius:10px;font-family:inherit;font-size:13px;font-weight:700;cursor:pointer;transition:.15s}
    .btn:hover{border-color:var(--accent);background:#1e2e52}
    .btn-primary{background:linear-gradient(135deg,#2563eb,#0ea5e9);border-color:transparent}
    .btn-primary:hover{filter:brightness(1.1)}
    .btn-ok{background:#059669;border-color:transparent}
    .btn-danger{background:rgba(239,68,68,.15);border-color:rgba(239,68,68,.4);color:#fca5a5}
    .btn:disabled{opacity:.55;cursor:not-allowed}
    .wrap{max-width:1280px;margin:0 auto;padding:22px 18px 40px;display:grid;grid-template-columns:430px 1fr;gap:20px}
    @media(max-width:980px){.wrap{grid-template-columns:1fr}}
    .panel{background:var(--card);border:1px solid var(--border);border-radius:18px;padding:18px}
    .panel h2{margin:0 0 12px;font-size:16px;color:#fff;display:flex;align-items:center;justify-content:space-between}
    label{display:block;font-size:12px;color:var(--muted);margin:10px 0 4px;font-weight:700}
    input,select,textarea{width:100%;background:#091022;border:1px solid var(--border);border-radius:10px;color:#fff;padding:9px 11px;font-family:inherit;font-size:13px;outline:none}
    input:focus,select:focus,textarea:focus{border-color:var(--accent)}
    textarea{min-height:150px;resize:vertical;line-height:1.55}
    .drop{border:2px dashed #2b3f66;border-radius:14px;padding:18px;text-align:center;background:#091124;cursor:pointer;transition:.15s;margin-bottom:10px}
    .drop:hover{border-color:var(--accent);background:#0d1935}
    .drop small{display:block;color:var(--muted);margin-top:4px;font-size:11px}
    .row2{display:grid;grid-template-columns:1fr 1fr;gap:10px}
    .status{margin-top:10px;padding:9px 12px;border-radius:10px;font-size:12px;background:#0b162e;border:1px solid var(--border);color:#bae6fd;display:none}
    .status.show{display:block}
    .status.err{border-color:rgba(239,68,68,.5);color:#fecaca;background:rgba(127,29,29,.25)}
    .status.ok{border-color:rgba(16,185,129,.5);color:#a7f3d0;background:rgba(6,78,59,.25)}
    .history-list{display:flex;flex-direction:column;gap:8px;max-height:220px;overflow:auto;margin-top:10px}
    .h-item{display:flex;align-items:center;justify-content:space-between;gap:8px;background:#0a1326;border:1px solid var(--border);border-radius:10px;padding:8px 10px;font-size:12px}
    .h-item button{padding:4px 8px;font-size:11px}
    .preview-toolbar{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:14px}
    .score-pill{background:rgba(16,185,129,.15);border:1px solid rgba(16,185,129,.4);color:#6ee7b7;padding:4px 12px;border-radius:999px;font-weight:800;font-size:13px}
    /* Printable A4 Resume Sheet */
    #cv-sheet{background:#fff;color:#0f172a;border-radius:10px;padding:34px 38px;min-height:680px;box-shadow:0 20px 60px rgba(0,0,0,.4);line-height:1.55;font-size:13px}
    #cv-sheet .empty{color:#64748b;text-align:center;padding:120px 20px}
    #cv-sheet h1{margin:0;font-size:24px;color:#0f172a;font-weight:800}
    #cv-sheet .headline{color:#1d4ed8;font-weight:700;font-size:14px;margin:2px 0 8px}
    #cv-sheet .contact{color:#475569;font-size:11.5px;border-bottom:2px solid #0f172a;padding-bottom:10px;margin-bottom:14px;display:flex;flex-wrap:wrap;gap:12px}
    #cv-sheet .sec{margin-bottom:14px}
    #cv-sheet .sec-title{font-size:12.5px;font-weight:800;color:#1e3a8a;text-transform:uppercase;border-bottom:1px solid #cbd5e1;padding-bottom:3px;margin:0 0 8px;letter-spacing:.3px}
    #cv-sheet .skills{display:flex;flex-wrap:wrap;gap:6px}
    #cv-sheet .skill{background:#eff6ff;color:#1e3a8a;border:1px solid #bfdbfe;border-radius:6px;padding:2px 9px;font-size:11.5px;font-weight:600}
    #cv-sheet .exp{margin-bottom:10px}
    #cv-sheet .exp-head{display:flex;justify-content:space-between;gap:10px;font-weight:700;color:#0f172a;font-size:13px}
    #cv-sheet .exp-sub{color:#475569;font-size:11.5px;margin-bottom:3px}
    #cv-sheet ul{margin:4px 0 0;padding-inline-start:18px}
    #cv-sheet li{margin:2px 0}
    .tips{margin-top:14px;background:#0a1326;border:1px solid var(--border);border-radius:12px;padding:12px 14px;font-size:12px;color:#cbd5e1}
    /* Auth Modal */
    .modal-bg{position:fixed;inset:0;background:rgba(2,6,23,.78);display:none;align-items:center;justify-content:center;z-index:50;padding:16px}
    .modal-bg.show{display:flex}
    .modal{width:100%;max-width:400px;background:var(--card);border:1px solid var(--border);border-radius:18px;padding:22px}
    .modal h3{margin:0 0 12px;font-size:18px}
    .tabs{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:12px}
    .tabs button{padding:8px;border-radius:8px;border:1px solid var(--border);background:#0a1326;color:var(--muted);cursor:pointer;font-family:inherit;font-weight:700}
    .tabs button.active{background:#1e3a8a;color:#fff;border-color:#3b82f6}
    /* Vector PDF Print Rules */
    @page{size:A4;margin:12mm}
    @media print{
      body{background:#fff!important;color:#000!important}
      .topbar,.left-col,.preview-toolbar,.tips,.modal-bg{display:none!important}
      .wrap{display:block;padding:0;margin:0;max-width:none}
      .panel{border:none;background:#fff;padding:0}
      #cv-sheet{box-shadow:none;padding:0;min-height:0;border-radius:0}
    }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand">
      <span>HirePath AI™</span>
      <span class="badge">Cloudflare Workers • Free</span>
    </div>
    <div class="actions">
      <span id="ai-badge" style="font-size:11px;color:var(--muted)">جارٍ فحص الخادم...</span>
      <span id="user-pill" style="font-size:12px;color:#93c5fd;font-weight:700"></span>
      <button class="btn" id="btn-auth" onclick="openAuth()">تسجيل الدخول</button>
      <button class="btn btn-danger" id="btn-logout" style="display:none" onclick="logout()">خروج</button>
    </div>
  </header>

  <main class="wrap">
    <!-- Left Column: Input -->
    <section class="left-col" style="display:flex;flex-direction:column;gap:16px">
      <div class="panel">
        <h2><span>1. إدخال السيرة الذاتية</span><span style="font-size:11px;color:#6ee7b7">بدون رفع للملف على السيرفر</span></h2>

        <label class="drop" for="cv-file">
          <strong>📄 اضغط لاختيار ملف PDF أو Word (.docx)</strong>
          <small>يتم استخراج النص مجاناً داخل متصفحك عبر pdf.js و mammoth.js</small>
        </label>
        <input type="file" id="cv-file" accept=".pdf,.docx,.txt" style="display:none" onchange="handleFile(this.files[0])" />

        <label for="raw-text">أو الصق نص السيرة الذاتية / بياناتك المهنية مباشرة:</label>
        <textarea id="raw-text" placeholder="الاسم، المسمى الوظيفي، الخبرات، الإنجازات، المهارات، المؤهلات..."></textarea>

        <div class="row2">
          <div>
            <label for="target-role">الوظيفة المستهدفة (اختياري)</label>
            <input id="target-role" placeholder="مثال: Senior Network Engineer" />
          </div>
          <div>
            <label for="cv-lang">لغة السيرة الذاتية</label>
            <select id="cv-lang">
              <option value="ar">العربية (RTL)</option>
              <option value="en">English (LTR)</option>
              <option value="both">حسب لغة المصدر</option>
            </select>
          </div>
        </div>

        <label for="ai-model">نموذج الذكاء الاصطناعي</label>
        <select id="ai-model">
          <option value="gemini-3.5-flash">gemini-3.5-flash (Standard — Fast)</option>
          <option value="gemini-3.8-flash">gemini-3.8-flash (Latest)</option>
          <option value="gemini-3.5-flash-lite">gemini-3.5-flash-lite (Economy)</option>
          <option value="gemini-2.5-pro">gemini-2.5-pro (Pro — High Accuracy)</option>
        </select>

        <button class="btn btn-primary" id="btn-generate" style="width:100%;margin-top:14px;padding:11px" onclick="generateCV()">
          ✨ هندسة السيرة الذاتية بالذكاء الاصطناعي
        </button>

        <div id="status-box" class="status"></div>
      </div>

      <div class="panel">
        <h2><span>سجل السير الذاتية المحفوظة (D1)</span><button class="btn" style="padding:4px 9px;font-size:11px" onclick="loadHistory()">تحديث</button></h2>
        <div id="history-list" class="history-list"><small style="color:var(--muted)">سجّل الدخول لحفظ واسترجاع جميع سيرك الذاتية من قاعدة بيانات Cloudflare D1.</small></div>
      </div>
    </section>

    <!-- Right Column: Live Preview & Export -->
    <section class="panel">
      <div class="preview-toolbar">
        <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
          <strong style="font-size:15px">2. المعاينة الفورية (A4 ATS)</strong>
          <span id="score-pill" class="score-pill" style="display:none">ATS: --%</span>
        </div>
        <div class="actions">
          <button class="btn btn-ok" id="btn-pdf" disabled onclick="exportPDF()">🖨️ تحميل PDF (Vector)</button>
          <button class="btn" id="btn-word" disabled onclick="exportWord()">📝 تحميل Word (.doc)</button>
        </div>
      </div>

      <article id="cv-sheet" dir="rtl">
        <div class="empty">
          <div style="font-size:42px;margin-bottom:10px">📄</div>
          <h3 style="margin:0 0 6px;color:#0f172a">معاينة السيرة الذاتية جاهزة</h3>
          <p style="margin:0;font-size:13px">ارفع ملف PDF/DOCX أو الصق بياناتك ثم اضغط <strong>هندسة السيرة الذاتية بالذكاء الاصطناعي</strong>.</p>
        </div>
      </article>

      <div id="tips-box" class="tips" style="display:none"></div>
    </section>
  </main>

  <!-- Auth Modal -->
  <div class="modal-bg" id="auth-modal">
    <div class="modal">
      <h3 id="auth-title">تسجيل الدخول</h3>
      <div class="tabs">
        <button id="tab-login" class="active" onclick="setAuthMode('login')">دخول</button>
        <button id="tab-reg" onclick="setAuthMode('register')">حساب جديد</button>
      </div>
      <div id="reg-name-wrap" style="display:none">
        <label>الاسم الكامل</label>
        <input id="auth-name" placeholder="مثال: محمود البرام" />
      </div>
      <label>البريد الإلكتروني</label>
      <input id="auth-email" type="email" placeholder="name@example.com" />
      <label>كلمة المرور</label>
      <input id="auth-pass" type="password" placeholder="••••••" />
      <div id="auth-err" class="status err"></div>
      <div style="display:flex;gap:8px;margin-top:14px">
        <button class="btn btn-primary" style="flex:1" onclick="submitAuth()">متابعة</button>
        <button class="btn" onclick="closeAuth()">إلغاء</button>
      </div>
    </div>
  </div>

<script>
if (window.pdfjsLib) {
  pdfjsLib.GlobalWorkerOptions.workerSrc = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';
}

let authMode = 'login';
let currentUser = null;
let currentCV = null;
let authToken = localStorage.getItem('hp_cf_token') || '';

function setStatus(msg, kind='') {
  const el = document.getElementById('status-box');
  el.textContent = msg;
  el.className = 'status show' + (kind ? ' ' + kind : '');
}
function authHeaders() {
  const h = { 'Content-Type': 'application/json' };
  if (authToken) h['Authorization'] = 'Bearer ' + authToken;
  return h;
}
function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}

// ---------- Init ----------
async function init() {
  try {
    const r = await fetch('/api/ai/status');
    const d = await r.json();
    const b = document.getElementById('ai-badge');
    b.textContent = d.configured ? ('✅ Gemini متصل (' + d.keys_count + ' مفتاح)') : '⚠️ أضف GEMINI_API_KEY في Cloudflare';
    b.style.color = d.configured ? '#6ee7b7' : '#fcd34d';
  } catch {}
  if (authToken) {
    const r = await fetch('/api/auth/verify', { method:'POST', headers: authHeaders() });
    if (r.ok) {
      const d = await r.json();
      setUser(d.user);
      loadHistory();
    } else {
      authToken = ''; localStorage.removeItem('hp_cf_token');
    }
  }
}

function setUser(u) {
  currentUser = u;
  document.getElementById('user-pill').textContent = u ? ('👤 ' + (u.full_name || u.email)) : '';
  document.getElementById('btn-auth').style.display = u ? 'none' : '';
  document.getElementById('btn-logout').style.display = u ? '' : 'none';
}

// ---------- Auth ----------
function openAuth(){ document.getElementById('auth-modal').classList.add('show'); document.getElementById('auth-err').className='status err'; }
function closeAuth(){ document.getElementById('auth-modal').classList.remove('show'); }
function setAuthMode(m) {
  authMode = m;
  document.getElementById('tab-login').classList.toggle('active', m==='login');
  document.getElementById('tab-reg').classList.toggle('active', m==='register');
  document.getElementById('reg-name-wrap').style.display = m==='register' ? '' : 'none';
  document.getElementById('auth-title').textContent = m==='login' ? 'تسجيل الدخول' : 'إنشاء حساب جديد';
}
async function submitAuth() {
  const errEl = document.getElementById('auth-err');
  errEl.className = 'status err';
  const payload = {
    email: document.getElementById('auth-email').value.trim(),
    password: document.getElementById('auth-pass').value,
    full_name: document.getElementById('auth-name').value.trim(),
  };
  const r = await fetch(authMode==='login' ? '/api/auth/login' : '/api/auth/register', {
    method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)
  });
  const d = await r.json().catch(()=>({}));
  if (!r.ok) { errEl.textContent = d.detail || 'فشلت العملية'; errEl.className = 'status err show'; return; }
  authToken = d.token || '';
  if (authToken) localStorage.setItem('hp_cf_token', authToken);
  setUser(d.user);
  closeAuth();
  loadHistory();
  setStatus('تم تسجيل الدخول وحفظ الاتصال بقاعدة Cloudflare D1 بنجاح ✅', 'ok');
}
async function logout() {
  await fetch('/api/auth/logout', { method:'POST', headers: authHeaders() }).catch(()=>{});
  authToken = ''; localStorage.removeItem('hp_cf_token');
  setUser(null);
  document.getElementById('history-list').innerHTML = '<small style="color:var(--muted)">تم تسجيل الخروج.</small>';
}

// ---------- Client-Side File Extraction (ZERO server cost) ----------
async function handleFile(file) {
  if (!file) return;
  const name = file.name.toLowerCase();
  setStatus('جارٍ قراءة الملف داخل متصفحك: ' + file.name + ' ...');
  try {
    let text = '';
    if (name.endsWith('.txt')) {
      text = await file.text();
    } else if (name.endsWith('.docx')) {
      const buf = await file.arrayBuffer();
      const res = await mammoth.extractRawText({ arrayBuffer: buf });
      text = res.value || '';
    } else if (name.endsWith('.pdf')) {
      const buf = await file.arrayBuffer();
      const pdf = await pdfjsLib.getDocument({ data: buf }).promise;
      const pages = [];
      for (let i = 1; i <= pdf.numPages; i++) {
        const page = await pdf.getPage(i);
        const content = await page.getTextContent();
        pages.push(content.items.map(it => it.str).join(' '));
      }
      text = pages.join('\\n\\n');
    } else {
      throw new Error('صيغة غير مدعومة — استخدم PDF أو DOCX أو TXT.');
    }
    text = text.trim();
    if (!text) throw new Error('لم يتم العثور على نص داخل الملف (قد يكون صورة ممسوحة ضوئياً).');
    document.getElementById('raw-text').value = text;
    setStatus('تم استخراج النص بنجاح (' + text.length + ' حرف) داخل متصفحك بدون رفع الملف للسيرفر ✅', 'ok');
  } catch (e) {
    setStatus(e.message || 'تعذر قراءة الملف', 'err');
  }
}

// ---------- AI CV Generation ----------
async function generateCV() {
  const raw_text = document.getElementById('raw-text').value.trim();
  if (raw_text.length < 20) { setStatus('يرجى رفع ملف أو لصق نص السيرة الذاتية أولاً.', 'err'); return; }
  const btn = document.getElementById('btn-generate');
  btn.disabled = true;
  setStatus('⏳ جارٍ تحليل وصياغة السيرة الذاتية عبر Gemini REST API...');
  try {
    const r = await fetch('/api/cv/generate', {
      method:'POST',
      headers: authHeaders(),
      body: JSON.stringify({
        raw_text,
        target_role: document.getElementById('target-role').value.trim(),
        language: document.getElementById('cv-lang').value,
        model: document.getElementById('ai-model').value,
      })
    });
    const d = await r.json().catch(()=>({}));
    if (!r.ok) throw new Error(d.detail || ('HTTP ' + r.status));
    renderCV(d.cv, document.getElementById('cv-lang').value);
    setStatus('✅ تم إنشاء السيرة الذاتية بنجاح باستخدام ' + (d.modelUsed || 'Gemini') + (d.saved_output_id ? ' وحفظها في D1!' : '!'), 'ok');
    if (currentUser) loadHistory();
  } catch (e) {
    setStatus('خطأ: ' + (e.message || 'فشل التوليد'), 'err');
  } finally {
    btn.disabled = false;
  }
}

function renderCV(cv, lang) {
  currentCV = cv;
  const isAr = lang === 'ar' || (lang !== 'en' && /[\\u0600-\\u06FF]/.test((cv.full_name||'') + ' ' + (cv.summary||'')));
  const sheet = document.getElementById('cv-sheet');
  sheet.dir = isAr ? 'rtl' : 'ltr';
  const L = isAr ? {
    summary:'الملخص التنفيذي', skills:'المهارات الأساسية', exp:'الخبرات المهنية',
    edu:'المؤهلات العلمية', certs:'الشهادات والاعتمادات', langs:'اللغات', tips:'💡 توصيات رفع التوافق مع ATS:'
  } : {
    summary:'Executive Summary', skills:'Core Competencies', exp:'Professional Experience',
    edu:'Education', certs:'Certifications', langs:'Languages', tips:'💡 ATS Optimization Recommendations:'
  };

  const contacts = [cv.email, cv.phone, cv.location, cv.linkedin].filter(Boolean).map(esc);
  const skillsHtml = (cv.core_skills || []).map(s => '<span class="skill">' + esc(s) + '</span>').join('');
  const expHtml = (cv.experience || []).map(ex =>
    '<div class="exp">' +
      '<div class="exp-head"><span>' + esc(ex.role) + ' — ' + esc(ex.company) + '</span><span>' + esc(ex.period) + '</span></div>' +
      (ex.location ? '<div class="exp-sub">' + esc(ex.location) + '</div>' : '') +
      '<ul>' + (ex.achievements || []).map(a => '<li>' + esc(a) + '</li>').join('') + '</ul>' +
    '</div>'
  ).join('');
  const eduHtml = (cv.education || []).map(ed =>
    '<div class="exp"><div class="exp-head"><span>' + esc(ed.degree) + ' — ' + esc(ed.institution) + '</span><span>' + esc(ed.year) + '</span></div></div>'
  ).join('');

  sheet.innerHTML =
    '<h1>' + esc(cv.full_name || 'Candidate Name') + '</h1>' +
    '<div class="headline">' + esc(cv.headline || '') + '</div>' +
    (contacts.length ? '<div class="contact">' + contacts.map(c=>'<span>'+c+'</span>').join(' · ') + '</div>' : '') +
    (cv.summary ? '<div class="sec"><h4 class="sec-title">'+L.summary+'</h4><p style="margin:0">'+esc(cv.summary)+'</p></div>' : '') +
    (skillsHtml ? '<div class="sec"><h4 class="sec-title">'+L.skills+'</h4><div class="skills">'+skillsHtml+'</div></div>' : '') +
    (expHtml ? '<div class="sec"><h4 class="sec-title">'+L.exp+'</h4>'+expHtml+'</div>' : '') +
    (eduHtml ? '<div class="sec"><h4 class="sec-title">'+L.edu+'</h4>'+eduHtml+'</div>' : '') +
    ((cv.certifications||[]).length ? '<div class="sec"><h4 class="sec-title">'+L.certs+'</h4><ul>'+cv.certifications.map(c=>'<li>'+esc(c)+'</li>').join('')+'</ul></div>' : '') +
    ((cv.languages||[]).length ? '<div class="sec"><h4 class="sec-title">'+L.langs+'</h4><p style="margin:0">'+cv.languages.map(esc).join(' • ')+'</p></div>' : '');

  const sp = document.getElementById('score-pill');
  sp.style.display = '';
  sp.textContent = 'ATS: ' + (cv.ats_score || 85) + '%';

  const tips = document.getElementById('tips-box');
  if ((cv.ats_tips || []).length) {
    tips.style.display = '';
    tips.innerHTML = '<strong>' + L.tips + '</strong><ul>' + cv.ats_tips.map(t=>'<li>'+esc(t)+'</li>').join('') + '</ul>';
  } else tips.style.display = 'none';

  document.getElementById('btn-pdf').disabled = false;
  document.getElementById('btn-word').disabled = false;
}

// ---------- History (Cloudflare D1) ----------
async function loadHistory() {
  if (!currentUser) return;
  const r = await fetch('/api/user/outputs', { headers: authHeaders() });
  if (!r.ok) return;
  const d = await r.json();
  const list = document.getElementById('history-list');
  if (!d.outputs || !d.outputs.length) {
    list.innerHTML = '<small style="color:var(--muted)">لا توجد سير ذاتية محفوظة بعد.</small>';
    return;
  }
  list.innerHTML = d.outputs.map(o =>
    '<div class="h-item">' +
      '<span><strong>' + esc(o.title) + '</strong><br><small style="color:var(--muted)">' + esc((o.created_at||'').slice(0,16).replace('T',' ')) + '</small></span>' +
      '<span style="display:flex;gap:4px">' +
        '<button class="btn" onclick="openOutput(' + o.id + ')">فتح</button>' +
        '<button class="btn btn-danger" onclick="delOutput(' + o.id + ')">حذف</button>' +
      '</span>' +
    '</div>'
  ).join('');
}
async function openOutput(id) {
  const r = await fetch('/api/user/outputs/' + id, { headers: authHeaders() });
  if (!r.ok) return;
  const d = await r.json();
  if (d.payload) renderCV(d.payload, document.getElementById('cv-lang').value);
}
async function delOutput(id) {
  await fetch('/api/user/outputs/' + id, { method:'DELETE', headers: authHeaders() });
  loadHistory();
}

// ---------- Zero-Cost Client-Side Exports ----------
function exportPDF() {
  if (!currentCV) return;
  window.print();
}
function exportWord() {
  if (!currentCV) return;
  const sheet = document.getElementById('cv-sheet');
  const dir = sheet.dir || 'rtl';
  const html = '<html xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:w="urn:schemas-microsoft-com:office:word" dir="'+dir+'">' +
    '<head><meta charset="utf-8"><style>body{font-family:Arial,Tahoma,sans-serif;color:#0f172a;line-height:1.5}h1{margin:0;font-size:22pt}.headline{color:#1d4ed8;font-weight:bold;margin:4px 0 8px}.sec-title{color:#1e3a8a;border-bottom:1px solid #cbd5e1;margin-top:14px;font-size:12pt}.skill{display:inline-block;margin:2px 4px;padding:2px 6px;background:#eff6ff}</style></head>' +
    '<body>' + sheet.innerHTML + '</body></html>';
  const blob = new Blob(['\\ufeff' + html], { type: 'application/msword' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  const safeName = (currentCV.full_name || 'HirePath_CV').replace(/[^a-zA-Z0-9\\u0600-\\u06FF_-]+/g, '_');
  a.download = safeName + '.doc';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1500);
}

init();
</script>
</body>
</html>`;
