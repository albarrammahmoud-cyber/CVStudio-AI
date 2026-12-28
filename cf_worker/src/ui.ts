/**
 * HirePath AI™ — Phase 3 Free Cloudflare Workers Frontend UI (5 Career Studios)
 * 1. CV Studio (Client-side PDF/DOCX parse + Gemini JSON + Vector PDF / Word export)
 * 2. ATS Match Analyzer
 * 3. Cover Letter Studio
 * 4. LinkedIn Profile Optimizer
 * 5. Portfolio Live Website Generator (/p/:slug hosted on Cloudflare D1)
 */

export const APP_HTML = `<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>HirePath AI™ — المنصة المتكاملة (Cloudflare Free Edition)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet" />
  <script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/mammoth/1.8.0/mammoth.browser.min.js"></script>
  <style>
    :root{--bg:#060c1a;--card:#0f172a;--border:#1e293b;--text:#e2e8f0;--muted:#94a3b8;--accent:#38bdf8;--ok:#10b981;--warn:#f59e0b;--danger:#ef4444}
    *{box-sizing:border-box}
    body{margin:0;font-family:'Cairo','Inter',system-ui,sans-serif;background:radial-gradient(circle at top,#0f2347 0%,var(--bg) 52%);color:var(--text);min-height:100vh}
    .topbar{position:sticky;top:0;z-index:20;background:rgba(6,12,26,.92);backdrop-filter:blur(12px);border-bottom:1px solid var(--border);padding:12px 20px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
    .brand{display:flex;align-items:center;gap:10px;font-weight:800;font-size:18px;color:#fff}
    .badge{background:rgba(16,185,129,.15);color:#6ee7b7;border:1px solid rgba(16,185,129,.35);padding:2px 10px;border-radius:999px;font-size:11px;font-weight:700}
    .studio-bar{max-width:1280px;margin:14px auto 0;padding:0 18px;display:flex;gap:8px;flex-wrap:wrap}
    .studio-tab{border:1px solid var(--border);background:#0c1528;color:var(--muted);padding:9px 15px;border-radius:12px;font-family:inherit;font-size:13px;font-weight:700;cursor:pointer;transition:.15s}
    .studio-tab:hover{color:#fff;border-color:#334e7c}
    .studio-tab.active{background:linear-gradient(135deg,#2563eb,#0ea5e9);color:#fff;border-color:transparent}
    .actions{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
    .btn{border:1px solid var(--border);background:#17223b;color:#fff;padding:8px 14px;border-radius:10px;font-family:inherit;font-size:13px;font-weight:700;cursor:pointer;transition:.15s;text-decoration:none;display:inline-flex;align-items:center;gap:6px}
    .btn:hover{border-color:var(--accent);background:#1e2e52}
    .btn-primary{background:linear-gradient(135deg,#2563eb,#0ea5e9);border-color:transparent}
    .btn-ok{background:#059669;border-color:transparent}
    .btn-danger{background:rgba(239,68,68,.15);border-color:rgba(239,68,68,.4);color:#fca5a5}
    .btn:disabled{opacity:.55;cursor:not-allowed}
    .wrap{max-width:1280px;margin:0 auto;padding:16px 18px 40px;display:grid;grid-template-columns:430px 1fr;gap:20px}
    @media(max-width:980px){.wrap{grid-template-columns:1fr}}
    .panel{background:var(--card);border:1px solid var(--border);border-radius:18px;padding:18px}
    .panel h2{margin:0 0 10px;font-size:15px;color:#fff;display:flex;align-items:center;justify-content:space-between;gap:8px}
    label{display:block;font-size:12px;color:var(--muted);margin:10px 0 4px;font-weight:700}
    input,select,textarea{width:100%;background:#091022;border:1px solid var(--border);border-radius:10px;color:#fff;padding:9px 11px;font-family:inherit;font-size:13px;outline:none}
    input:focus,select:focus,textarea:focus{border-color:var(--accent)}
    textarea{min-height:130px;resize:vertical;line-height:1.55}
    .drop{border:2px dashed #2b3f66;border-radius:14px;padding:14px;text-align:center;background:#091124;cursor:pointer;margin-bottom:8px}
    .drop:hover{border-color:var(--accent);background:#0d1935}
    .drop small{display:block;color:var(--muted);margin-top:3px;font-size:11px}
    .row2{display:grid;grid-template-columns:1fr 1fr;gap:10px}
    .status{margin-top:10px;padding:9px 12px;border-radius:10px;font-size:12px;background:#0b162e;border:1px solid var(--border);color:#bae6fd;display:none}
    .status.show{display:block}.status.err{border-color:rgba(239,68,68,.5);color:#fecaca;background:rgba(127,29,29,.25)}.status.ok{border-color:rgba(16,185,129,.5);color:#a7f3d0;background:rgba(6,78,59,.25)}
    .history-list{display:flex;flex-direction:column;gap:8px;max-height:220px;overflow:auto;margin-top:10px}
    .h-item{display:flex;align-items:center;justify-content:space-between;gap:8px;background:#0a1326;border:1px solid var(--border);border-radius:10px;padding:8px 10px;font-size:12px}
    .h-item button{padding:4px 8px;font-size:11px}
    .preview-toolbar{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:14px}
    .score-pill{background:rgba(16,185,129,.15);border:1px solid rgba(16,185,129,.4);color:#6ee7b7;padding:4px 12px;border-radius:999px;font-weight:800;font-size:13px}
    .chip{display:inline-block;padding:3px 10px;border-radius:999px;font-size:11.5px;font-weight:700;margin:3px}
    .chip-ok{background:rgba(16,185,129,.15);color:#6ee7b7;border:1px solid rgba(16,185,129,.35)}
    .chip-miss{background:rgba(239,68,68,.15);color:#fca5a5;border:1px solid rgba(239,68,68,.35)}
    .chip-blue{background:rgba(56,189,248,.14);color:#7dd3fc;border:1px solid rgba(56,189,248,.3)}
    .box{background:#091124;border:1px solid var(--border);border-radius:12px;padding:14px;margin-bottom:12px}
    .box h4{margin:0 0 8px;color:#7dd3fc;font-size:13px}
    .bar-wrap{height:9px;background:#1e293b;border-radius:99px;overflow:hidden;margin-top:4px}
    .bar-fill{height:100%;background:linear-gradient(90deg,#2563eb,#10b981)}
    #cv-sheet{background:#fff;color:#0f172a;border-radius:10px;padding:32px 36px;min-height:600px;box-shadow:0 20px 60px rgba(0,0,0,.4);line-height:1.55;font-size:13px}
    #cv-sheet .empty{color:#64748b;text-align:center;padding:110px 20px}
    #cv-sheet h1{margin:0;font-size:23px;color:#0f172a;font-weight:800}
    #cv-sheet .headline{color:#1d4ed8;font-weight:700;font-size:14px;margin:2px 0 8px}
    #cv-sheet .contact{color:#475569;font-size:11.5px;border-bottom:2px solid #0f172a;padding-bottom:10px;margin-bottom:14px;display:flex;flex-wrap:wrap;gap:10px}
    #cv-sheet .sec{margin-bottom:13px}
    #cv-sheet .sec-title{font-size:12.5px;font-weight:800;color:#1e3a8a;border-bottom:1px solid #cbd5e1;padding-bottom:3px;margin:0 0 7px}
    #cv-sheet .skills{display:flex;flex-wrap:wrap;gap:6px}
    #cv-sheet .skill{background:#eff6ff;color:#1e3a8a;border:1px solid #bfdbfe;border-radius:6px;padding:2px 9px;font-size:11.5px;font-weight:600}
    #cv-sheet .exp{margin-bottom:10px}
    #cv-sheet .exp-head{display:flex;justify-content:space-between;gap:10px;font-weight:700;color:#0f172a;font-size:13px}
    #cv-sheet .exp-sub{color:#475569;font-size:11.5px}
    #cv-sheet ul{margin:4px 0 0;padding-inline-start:18px}
    .tips{margin-top:14px;background:#0a1326;border:1px solid var(--border);border-radius:12px;padding:12px 14px;font-size:12px;color:#cbd5e1}
    .modal-bg{position:fixed;inset:0;background:rgba(2,6,23,.78);display:none;align-items:center;justify-content:center;z-index:50;padding:16px}
    .modal-bg.show{display:flex}
    .modal{width:100%;max-width:400px;background:var(--card);border:1px solid var(--border);border-radius:18px;padding:22px}
    .tabs{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:12px}
    .tabs button{padding:8px;border-radius:8px;border:1px solid var(--border);background:#0a1326;color:var(--muted);cursor:pointer;font-family:inherit;font-weight:700}
    .tabs button.active{background:#1e3a8a;color:#fff;border-color:#3b82f6}
    .extra-field{display:none}
    .result-pane{display:none}.result-pane.active{display:block}
    @page{size:A4;margin:12mm}
    @media print{
      body{background:#fff!important;color:#000!important}
      .topbar,.studio-bar,.left-col,.preview-toolbar,.tips,.modal-bg{display:none!important}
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
      <span class="badge">Phase 3 • 5 Studios Free</span>
    </div>
    <div class="actions">
      <span id="ai-badge" style="font-size:11px;color:var(--muted)">جارٍ فحص الخادم...</span>
      <span id="user-pill" style="font-size:12px;color:#93c5fd;font-weight:700"></span>
      <button class="btn" id="btn-auth" onclick="openAuth()">تسجيل الدخول</button>
      <button class="btn btn-danger" id="btn-logout" style="display:none" onclick="logout()">خروج</button>
    </div>
  </header>

  <nav class="studio-bar" id="studio-bar">
    <button class="studio-tab active" data-s="cv" onclick="switchStudio('cv')">📄 استوديو السيرة الذاتية</button>
    <button class="studio-tab" data-s="ats" onclick="switchStudio('ats')">🎯 محلل التوافق ATS</button>
    <button class="studio-tab" data-s="cl" onclick="switchStudio('cl')">✉️ مولّد خطاب التقديم</button>
    <button class="studio-tab" data-s="li" onclick="switchStudio('li')">💼 محسّن LinkedIn</button>
    <button class="studio-tab" data-s="pf" onclick="switchStudio('pf')">🌐 استوديو البورتفوليو</button>
  </nav>

  <main class="wrap">
    <!-- Left Column: Shared CV Input + Studio Controls -->
    <section class="left-col" style="display:flex;flex-direction:column;gap:16px">
      <div class="panel">
        <h2><span id="panel-title">استوديو السيرة الذاتية</span><span style="font-size:11px;color:#6ee7b7">معالجة داخل متصفحك</span></h2>

        <label class="drop" for="cv-file">
          <strong>📄 ارفع ملف PDF أو Word (.docx) أو TXT</strong>
          <small>تُقرأ البيانات داخل متصفحك مجاناً وتُستخدم في جميع الاستوديوهات الخمسة</small>
        </label>
        <input type="file" id="cv-file" accept=".pdf,.docx,.txt" style="display:none" onchange="handleFile(this.files[0])" />

        <label for="raw-text">نص السيرة الذاتية / بياناتك المهنية:</label>
        <textarea id="raw-text" placeholder="الاسم، المسمى الوظيفي، الخبرات، الإنجازات، المهارات، المؤهلات..."></textarea>

        <!-- Studio-specific fields -->
        <div id="f-jd" class="extra-field">
          <label for="jd-text">الوصف الوظيفي (Job Description):</label>
          <textarea id="jd-text" style="min-height:110px" placeholder="الصق متطلبات الوظيفة هنا لتحليل التوافق أو تخصيص خطاب التقديم..."></textarea>
        </div>
        <div id="f-company" class="extra-field row2">
          <div>
            <label for="company-name">اسم الشركة</label>
            <input id="company-name" placeholder="مثال: Microsoft / Vodafone" />
          </div>
          <div>
            <label for="cl-tone">نبرة الخطاب</label>
            <select id="cl-tone">
              <option value="Executive">تنفيذية (Executive)</option>
              <option value="Confident">واثقة (Confident)</option>
              <option value="Warm">ودودة ومهنية (Warm)</option>
            </select>
          </div>
        </div>
        <div id="f-fullname" class="extra-field">
          <label for="pf-name">الاسم الكامل لرابط البورتفوليو</label>
          <input id="pf-name" placeholder="مثال: Mahmoud Albarram" />
        </div>

        <div class="row2">
          <div>
            <label for="target-role">الوظيفة المستهدفة</label>
            <input id="target-role" placeholder="Senior Network Engineer" />
          </div>
          <div>
            <label for="cv-lang">اللغة</label>
            <select id="cv-lang">
              <option value="ar">العربية (RTL)</option>
              <option value="en">English (LTR)</option>
              <option value="both">حسب المصدر</option>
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

        <button class="btn btn-primary" id="btn-run" style="width:100%;margin-top:14px;padding:11px;justify-content:center" onclick="runStudio()">
          ✨ هندسة السيرة الذاتية بالذكاء الاصطناعي
        </button>

        <div id="status-box" class="status"></div>
      </div>

      <div class="panel">
        <h2><span>السجل المحفوظ (Cloudflare D1)</span><button class="btn" style="padding:4px 9px;font-size:11px" onclick="loadHistory()">تحديث</button></h2>
        <div id="history-list" class="history-list"><small style="color:var(--muted)">سجّل الدخول لحفظ واسترجاع نتائجك من قاعدة بيانات D1.</small></div>
      </div>
    </section>

    <!-- Right Column: Studio Result Panes -->
    <section class="panel">
      <!-- CV Pane -->
      <div id="pane-cv" class="result-pane active">
        <div class="preview-toolbar">
          <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
            <strong>معاينة السيرة الذاتية (A4 ATS)</strong>
            <span id="score-pill" class="score-pill" style="display:none">ATS: --%</span>
          </div>
          <div class="actions">
            <button class="btn btn-ok" id="btn-pdf" disabled onclick="window.print()">🖨️ تحميل PDF</button>
            <button class="btn" id="btn-word" disabled onclick="exportWord()">📝 تحميل Word</button>
          </div>
        </div>
        <article id="cv-sheet" dir="rtl">
          <div class="empty"><div style="font-size:40px;margin-bottom:8px">📄</div><h3 style="margin:0 0 6px;color:#0f172a">معاينة السيرة الذاتية جاهزة</h3><p style="margin:0;font-size:13px">ارفع ملف PDF/DOCX أو الصق بياناتك ثم اضغط زر التوليد.</p></div>
        </article>
        <div id="tips-box" class="tips" style="display:none"></div>
      </div>

      <!-- ATS Pane -->
      <div id="pane-ats" class="result-pane">
        <h3 style="margin:0 0 12px">🎯 تقرير التوافق مع الوصف الوظيفي (ATS)</h3>
        <div id="ats-result"><div class="box"><small style="color:var(--muted)">أدخل السيرة الذاتية + الوصف الوظيفي ثم اضغط <strong>تحليل التوافق ATS</strong>.</small></div></div>
      </div>

      <!-- Cover Letter Pane -->
      <div id="pane-cl" class="result-pane">
        <div class="preview-toolbar">
          <h3 style="margin:0">✉️ خطاب التقديم الاحترافي</h3>
          <button class="btn btn-ok" id="btn-copy-cl" disabled onclick="copyText('cl-copy-src')">📋 نسخ الخطاب</button>
        </div>
        <div id="cl-result"><div class="box"><small style="color:var(--muted)">اضغط <strong>توليد خطاب التقديم</strong> لإنشاء خطاب مخصص للشركة والوظيفة.</small></div></div>
        <textarea id="cl-copy-src" style="display:none"></textarea>
      </div>

      <!-- LinkedIn Pane -->
      <div id="pane-li" class="result-pane">
        <div class="preview-toolbar">
          <h3 style="margin:0">💼 محسّن ملف LinkedIn</h3>
          <button class="btn btn-ok" id="btn-copy-li" disabled onclick="copyText('li-copy-src')">📋 نسخ قسم About</button>
        </div>
        <div id="li-result"><div class="box"><small style="color:var(--muted)">اضغط <strong>تحسين ملف LinkedIn</strong> للحصول على 3 عناوين SEO وقسم About احترافي.</small></div></div>
        <textarea id="li-copy-src" style="display:none"></textarea>
      </div>

      <!-- Portfolio Pane -->
      <div id="pane-pf" class="result-pane">
        <h3 style="margin:0 0 12px">🌐 استوديو البورتفوليو الشخصي (رابط حي مجاني)</h3>
        <div id="pf-result"><div class="box"><small style="color:var(--muted)">اضغط <strong>بناء موقع البورتفوليو</strong> لإنشاء صفحة شخصية فورية على رابط عام مجاني داخل Cloudflare D1.</small></div></div>
      </div>
    </section>
  </main>

  <!-- Auth Modal -->
  <div class="modal-bg" id="auth-modal">
    <div class="modal">
      <h3 id="auth-title" style="margin:0 0 12px">تسجيل الدخول</h3>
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
        <button class="btn btn-primary" style="flex:1;justify-content:center" onclick="submitAuth()">متابعة</button>
        <button class="btn" onclick="closeAuth()">إلغاء</button>
      </div>
    </div>
  </div>

<script>
if (window.pdfjsLib) {
  pdfjsLib.GlobalWorkerOptions.workerSrc = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';
}

let activeStudio = 'cv', authMode = 'login', currentUser = null, currentCV = null;
let authToken = localStorage.getItem('hp_cf_token') || '';

const STUDIO_META = {
  cv: { title:'استوديو السيرة الذاتية', btn:'✨ هندسة السيرة الذاتية بالذكاء الاصطناعي' },
  ats:{ title:'محلل التوافق ATS',       btn:'🎯 تحليل التوافق مع الوصف الوظيفي' },
  cl: { title:'مولّد خطاب التقديم',     btn:'✉️ توليد خطاب التقديم المخصص' },
  li: { title:'محسّن ملف LinkedIn',     btn:'💼 تحسين ملف LinkedIn بالـ SEO' },
  pf: { title:'استوديو البورتفوليو',     btn:'🌐 بناء موقع البورتفوليو الحي الآن' },
};

function switchStudio(s) {
  activeStudio = s;
  document.querySelectorAll('.studio-tab').forEach(b => b.classList.toggle('active', b.dataset.s === s));
  document.querySelectorAll('.result-pane').forEach(p => p.classList.remove('active'));
  document.getElementById('pane-' + s).classList.add('active');
  document.getElementById('panel-title').textContent = STUDIO_META[s].title;
  document.getElementById('btn-run').textContent = STUDIO_META[s].btn;
  document.getElementById('f-jd').style.display = (s==='ats' || s==='cl') ? 'block' : 'none';
  document.getElementById('f-company').style.display = (s==='cl') ? 'grid' : 'none';
  document.getElementById('f-fullname').style.display = (s==='pf') ? 'block' : 'none';
}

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
async function copyText(id) {
  await navigator.clipboard.writeText(document.getElementById(id).value || '');
  setStatus('تم النسخ إلى الحافظة ✅', 'ok');
}

async function init() {
  try {
    const d = await (await fetch('/api/ai/status')).json();
    const b = document.getElementById('ai-badge');
    b.textContent = d.configured ? ('✅ Gemini متصل (' + d.keys_count + ' مفتاح)') : '⚠️ أضف GEMINI_API_KEY';
    b.style.color = d.configured ? '#6ee7b7' : '#fcd34d';
  } catch {}
  if (authToken) {
    const r = await fetch('/api/auth/verify', { method:'POST', headers: authHeaders() });
    if (r.ok) { const d = await r.json(); setUser(d.user); loadHistory(); }
    else { authToken=''; localStorage.removeItem('hp_cf_token'); }
  }
}
function setUser(u) {
  currentUser = u;
  document.getElementById('user-pill').textContent = u ? ('👤 ' + (u.full_name || u.email)) : '';
  document.getElementById('btn-auth').style.display = u ? 'none' : '';
  document.getElementById('btn-logout').style.display = u ? '' : 'none';
}
function openAuth(){ document.getElementById('auth-modal').classList.add('show'); document.getElementById('auth-err').className='status err'; }
function closeAuth(){ document.getElementById('auth-modal').classList.remove('show'); }
function setAuthMode(m){
  authMode = m;
  document.getElementById('tab-login').classList.toggle('active', m==='login');
  document.getElementById('tab-reg').classList.toggle('active', m==='register');
  document.getElementById('reg-name-wrap').style.display = m==='register' ? '' : 'none';
  document.getElementById('auth-title').textContent = m==='login' ? 'تسجيل الدخول' : 'إنشاء حساب جديد';
}
async function submitAuth(){
  const errEl = document.getElementById('auth-err'); errEl.className='status err';
  const r = await fetch(authMode==='login'?'/api/auth/login':'/api/auth/register', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({
      email: document.getElementById('auth-email').value.trim(),
      password: document.getElementById('auth-pass').value,
      full_name: document.getElementById('auth-name').value.trim(),
    })
  });
  const d = await r.json().catch(()=>({}));
  if(!r.ok){ errEl.textContent=d.detail||'فشلت العملية'; errEl.className='status err show'; return; }
  authToken = d.token || ''; if(authToken) localStorage.setItem('hp_cf_token', authToken);
  setUser(d.user); closeAuth(); loadHistory();
  setStatus('تم تسجيل الدخول بنجاح ✅', 'ok');
}
async function logout(){
  await fetch('/api/auth/logout', { method:'POST', headers: authHeaders() }).catch(()=>{});
  authToken=''; localStorage.removeItem('hp_cf_token'); setUser(null);
  document.getElementById('history-list').innerHTML = '<small style="color:var(--muted)">تم تسجيل الخروج.</small>';
}

async function handleFile(file){
  if(!file) return;
  const name = file.name.toLowerCase();
  setStatus('جارٍ قراءة الملف داخل متصفحك: ' + file.name + ' ...');
  try{
    let text = '';
    if(name.endsWith('.txt')) text = await file.text();
    else if(name.endsWith('.docx')) {
      const res = await mammoth.extractRawText({ arrayBuffer: await file.arrayBuffer() });
      text = res.value || '';
    } else if(name.endsWith('.pdf')) {
      const pdf = await pdfjsLib.getDocument({ data: await file.arrayBuffer() }).promise;
      const pages = [];
      for(let i=1;i<=pdf.numPages;i++){
        const c = await (await pdf.getPage(i)).getTextContent();
        pages.push(c.items.map(it=>it.str).join(' '));
      }
      text = pages.join('\\n\\n');
    } else throw new Error('صيغة غير مدعومة — استخدم PDF أو DOCX أو TXT.');
    text = text.trim();
    if(!text) throw new Error('لم يُعثر على نص (قد يكون الملف صورة ممسوحة ضوئياً).');
    document.getElementById('raw-text').value = text;
    setStatus('تم استخراج ' + text.length + ' حرف داخل متصفحك ✅', 'ok');
  } catch(e){ setStatus(e.message||'تعذر قراءة الملف', 'err'); }
}

async function runStudio(){
  const raw_text = document.getElementById('raw-text').value.trim();
  const jd_text = document.getElementById('jd-text').value.trim();
  const target_role = document.getElementById('target-role').value.trim();
  const language = document.getElementById('cv-lang').value;
  const model = document.getElementById('ai-model').value;
  if(raw_text.length < 20){ setStatus('يرجى رفع ملف أو لصق نص السيرة الذاتية أولاً.', 'err'); return; }
  if(activeStudio==='ats' && jd_text.length < 20){ setStatus('يرجى لصق الوصف الوظيفي لتحليل التوافق ATS.', 'err'); return; }

  const btn = document.getElementById('btn-run'); btn.disabled = true;
  setStatus('⏳ جارٍ المعالجة عبر Gemini REST API...');
  try {
    let url = '', body = {};
    if(activeStudio==='cv'){ url='/api/cv/generate'; body={ raw_text, target_role, language, model }; }
    else if(activeStudio==='ats'){ url='/api/ats/analyze'; body={ cv_text:raw_text, jd_text, language, model }; }
    else if(activeStudio==='cl'){ url='/api/cover-letter/generate'; body={ cv_text:raw_text, jd_text, target_role, company:document.getElementById('company-name').value.trim(), tone:document.getElementById('cl-tone').value, language, model }; }
    else if(activeStudio==='li'){ url='/api/linkedin/optimize'; body={ cv_text:raw_text, target_role, language, model }; }
    else if(activeStudio==='pf'){ url='/api/portfolio/generate'; body={ cv_text:raw_text, full_name:document.getElementById('pf-name').value.trim()||target_role, language, model }; }

    const r = await fetch(url, { method:'POST', headers:authHeaders(), body:JSON.stringify(body) });
    const d = await r.json().catch(()=>({}));
    if(!r.ok) throw new Error(d.detail || ('HTTP ' + r.status));

    if(activeStudio==='cv') renderCV(d.cv, language);
    else if(activeStudio==='ats') renderATS(d.ats);
    else if(activeStudio==='cl') renderCL(d.cover_letter);
    else if(activeStudio==='li') renderLI(d.linkedin);
    else if(activeStudio==='pf') renderPF(d);

    setStatus('✅ اكتملت العملية بنجاح باستخدام ' + (d.modelUsed||'Gemini') + '!', 'ok');
    if(currentUser) loadHistory();
  } catch(e){ setStatus('خطأ: ' + (e.message||'فشلت العملية'), 'err'); }
  finally { btn.disabled = false; }
}

function renderCV(cv, lang){
  currentCV = cv;
  const isAr = lang==='ar' || (lang!=='en' && /[\\u0600-\\u06FF]/.test((cv.full_name||'')+' '+(cv.summary||'')));
  const sheet = document.getElementById('cv-sheet'); sheet.dir = isAr?'rtl':'ltr';
  const L = isAr ? {s:'الملخص التنفيذي',k:'المهارات الأساسية',e:'الخبرات المهنية',d:'المؤهلات العلمية',c:'الشهادات',l:'اللغات',t:'💡 توصيات رفع نقاط ATS:'}
                 : {s:'Executive Summary',k:'Core Competencies',e:'Professional Experience',d:'Education',c:'Certifications',l:'Languages',t:'💡 ATS Tips:'};
  const contacts = [cv.email,cv.phone,cv.location,cv.linkedin].filter(Boolean).map(esc);
  sheet.innerHTML =
    '<h1>'+esc(cv.full_name||'Candidate')+'</h1><div class="headline">'+esc(cv.headline||'')+'</div>'+
    (contacts.length?'<div class="contact">'+contacts.join(' · ')+'</div>':'')+
    (cv.summary?'<div class="sec"><h4 class="sec-title">'+L.s+'</h4><p style="margin:0">'+esc(cv.summary)+'</p></div>':'')+
    ((cv.core_skills||[]).length?'<div class="sec"><h4 class="sec-title">'+L.k+'</h4><div class="skills">'+cv.core_skills.map(x=>'<span class="skill">'+esc(x)+'</span>').join('')+'</div></div>':'')+
    ((cv.experience||[]).length?'<div class="sec"><h4 class="sec-title">'+L.e+'</h4>'+cv.experience.map(ex=>'<div class="exp"><div class="exp-head"><span>'+esc(ex.role)+' — '+esc(ex.company)+'</span><span>'+esc(ex.period)+'</span></div>'+(ex.location?'<div class="exp-sub">'+esc(ex.location)+'</div>':'')+'<ul>'+(ex.achievements||[]).map(a=>'<li>'+esc(a)+'</li>').join('')+'</ul></div>').join('')+'</div>':'')+
    ((cv.education||[]).length?'<div class="sec"><h4 class="sec-title">'+L.d+'</h4>'+cv.education.map(ed=>'<div class="exp"><div class="exp-head"><span>'+esc(ed.degree)+' — '+esc(ed.institution)+'</span><span>'+esc(ed.year)+'</span></div></div>').join('')+'</div>':'')+
    ((cv.certifications||[]).length?'<div class="sec"><h4 class="sec-title">'+L.c+'</h4><ul>'+cv.certifications.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul></div>':'')+
    ((cv.languages||[]).length?'<div class="sec"><h4 class="sec-title">'+L.l+'</h4><p style="margin:0">'+cv.languages.map(esc).join(' • ')+'</p></div>':'');
  const sp = document.getElementById('score-pill'); sp.style.display=''; sp.textContent='ATS: '+(cv.ats_score||85)+'%';
  const tb = document.getElementById('tips-box');
  if((cv.ats_tips||[]).length){ tb.style.display=''; tb.innerHTML='<strong>'+L.t+'</strong><ul>'+cv.ats_tips.map(t=>'<li>'+esc(t)+'</li>').join('')+'</ul>'; } else tb.style.display='none';
  document.getElementById('btn-pdf').disabled=false; document.getElementById('btn-word').disabled=false;
}

function renderATS(a){
  const sec = a.section_scores || {};
  const bars = [['تطابق المهارات',sec.skills_match],['ملاءمة الخبرات',sec.experience_relevance],['تنسيق ATS',sec.ats_formatting],['الأرقام والإنجازات',sec.impact_metrics]];
  document.getElementById('ats-result').innerHTML =
    '<div class="box" style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px"><div><div style="font-size:12px;color:var(--muted)">نسبة التوافق</div><div style="font-size:34px;font-weight:800;color:#6ee7b7">'+esc(a.match_score??0)+'%</div></div><div style="flex:1;min-width:200px"><strong style="color:#fff">'+esc(a.verdict||'')+'</strong><p style="margin:4px 0 0;font-size:13px;color:#cbd5e1">'+esc(a.summary||'')+'</p></div></div>'+
    '<div class="box"><h4>تقييم الأقسام</h4>'+bars.map(([k,v])=>'<div style="margin-bottom:8px;font-size:12px"><span>'+k+': <strong>'+esc(v??0)+'%</strong></span><div class="bar-wrap"><div class="bar-fill" style="width:'+Math.min(100,Number(v||0))+'%"></div></div></div>').join('')+'</div>'+
    '<div class="box"><h4>الكلمات المتطابقة ✅</h4>'+(a.matched_keywords||[]).map(k=>'<span class="chip chip-ok">'+esc(k)+'</span>').join('')+'</div>'+
    '<div class="box"><h4>الكلمات الناقصة ⚠️</h4>'+(a.missing_keywords||[]).map(k=>'<span class="chip chip-miss">'+esc(k)+'</span>').join('')+'</div>'+
    '<div class="box"><h4>خطة التحسين الفورية</h4><ul>'+(a.action_plan||[]).map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul></div>';
}

function renderCL(cl){
  const full = [cl.subject ? 'Subject: '+cl.subject : '', '', cl.greeting||'', '', ...(cl.body_paragraphs||[]), '', cl.sign_off||''].join('\\n');
  document.getElementById('cl-copy-src').value = full;
  document.getElementById('btn-copy-cl').disabled = false;
  document.getElementById('cl-result').innerHTML =
    '<div class="box"><h4>'+esc(cl.subject||'خطاب التقديم')+'</h4><p style="font-weight:700">'+esc(cl.greeting||'')+'</p>'+(cl.body_paragraphs||[]).map(p=>'<p style="line-height:1.7">'+esc(p)+'</p>').join('')+'<p style="white-space:pre-line;font-weight:700;margin-top:14px">'+esc(cl.sign_off||'')+'</p></div>'+
    ((cl.key_highlights||[]).length?'<div class="box"><h4>أبرز نقاط القوة المُبرزة</h4><ul>'+cl.key_highlights.map(h=>'<li>'+esc(h)+'</li>').join('')+'</ul></div>':'');
}

function renderLI(li){
  document.getElementById('li-copy-src').value = li.about_section || '';
  document.getElementById('btn-copy-li').disabled = false;
  document.getElementById('li-result').innerHTML =
    '<div class="box"><h4>درجة تحسين SEO: <span style="color:#6ee7b7">'+esc(li.seo_score??85)+'%</span></h4></div>'+
    '<div class="box"><h4>3 خيارات للعنوان المهني (Headline)</h4><ul>'+(li.headlines||[]).map(h=>'<li style="margin:6px 0">'+esc(h)+'</li>').join('')+'</ul></div>'+
    '<div class="box"><h4>قسم نبذة عني (About)</h4><p style="white-space:pre-line;line-height:1.7;margin:0">'+esc(li.about_section||'')+'</p></div>'+
    '<div class="box"><h4>أهم المهارات المقترحة</h4>'+(li.top_skills||[]).map(s=>'<span class="chip chip-blue">'+esc(s)+'</span>').join('')+'</div>'+
    '<div class="box"><h4>تحسينات الخبرات</h4><ul>'+(li.experience_upgrades||[]).map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul></div>';
}

function renderPF(d){
  document.getElementById('pf-result').innerHTML =
    '<div class="box" style="text-align:center;padding:28px"><div style="font-size:44px;margin-bottom:8px">🚀</div><h3 style="margin:0 0 8px;color:#6ee7b7">موقع البورتفوليو الشخصي أصبح حياً الآن!</h3><p style="margin:0 0 16px;color:#cbd5e1;direction:ltr"><code>'+esc(d.url)+'</code></p><div style="display:flex;justify-content:center;gap:10px;flex-wrap:wrap"><a class="btn btn-primary" href="'+esc(d.url)+'" target="_blank">🌐 فتح الموقع الحي</a><button class="btn" onclick="navigator.clipboard.writeText(\\''+esc(d.url)+'\\');setStatus(\\'تم نسخ رابط البورتفوليو ✅\\',\\'ok\\')">📋 نسخ الرابط</button></div></div>'+
    '<iframe src="'+esc(d.url)+'" style="width:100%;height:540px;border:1px solid var(--border);border-radius:12px;background:#071022"></iframe>';
}

async function loadHistory(){
  if(!currentUser) return;
  const r = await fetch('/api/user/outputs', { headers: authHeaders() });
  if(!r.ok) return;
  const d = await r.json();
  const list = document.getElementById('history-list');
  if(!d.outputs || !d.outputs.length){ list.innerHTML='<small style="color:var(--muted)">لا توجد مخرجات محفوظة بعد.</small>'; return; }
  list.innerHTML = d.outputs.map(o =>
    '<div class="h-item"><span><strong>'+esc(o.title)+'</strong><br><small style="color:var(--muted)">'+esc(o.service_type)+' • '+esc((o.created_at||'').slice(0,16).replace('T',' '))+'</small></span><span style="display:flex;gap:4px"><button class="btn" onclick="openOutput('+o.id+')">فتح</button><button class="btn btn-danger" onclick="delOutput('+o.id+')">حذف</button></span></div>'
  ).join('');
}
async function openOutput(id){
  const r = await fetch('/api/user/outputs/'+id, { headers: authHeaders() });
  if(!r.ok) return;
  const d = await r.json();
  if(!d.payload) return;
  if(d.service_type==='cv'){ switchStudio('cv'); renderCV(d.payload, document.getElementById('cv-lang').value); }
  else if(d.service_type==='ats'){ switchStudio('ats'); renderATS(d.payload); }
  else if(d.service_type==='cover_letter'){ switchStudio('cl'); renderCL(d.payload); }
  else if(d.service_type==='linkedin'){ switchStudio('li'); renderLI(d.payload); }
}
async function delOutput(id){
  await fetch('/api/user/outputs/'+id, { method:'DELETE', headers: authHeaders() });
  loadHistory();
}

function exportWord(){
  if(!currentCV) return;
  const sheet = document.getElementById('cv-sheet');
  const html = '<html xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:w="urn:schemas-microsoft-com:office:word" dir="'+(sheet.dir||'rtl')+'"><head><meta charset="utf-8"><style>body{font-family:Arial,Tahoma,sans-serif;color:#0f172a;line-height:1.5}h1{margin:0;font-size:22pt}.headline{color:#1d4ed8;font-weight:bold;margin:4px 0 8px}.sec-title{color:#1e3a8a;border-bottom:1px solid #cbd5e1;margin-top:14px;font-size:12pt}.skill{display:inline-block;margin:2px 4px;padding:2px 6px;background:#eff6ff}</style></head><body>'+sheet.innerHTML+'</body></html>';
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob(['\\ufeff'+html], { type:'application/msword' }));
  a.download = (currentCV.full_name||'HirePath_CV').replace(/[^a-zA-Z0-9\\u0600-\\u06FF_-]+/g,'_') + '.doc';
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href), 1500);
}

init();
</script>
</body>
</html>`;
