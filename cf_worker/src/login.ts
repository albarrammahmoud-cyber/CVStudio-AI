/**
 * HirePath AI™ — Dedicated Full-Page Login & Register Portal (/login)
 * Mirrors the exact visual design of the original Railway auth screen:
 * Topbar (Home, Brand + Enterprise v4.0, 3-theme switcher, Language toggle)
 * Centered glass card with Login / Register tabs, password visibility toggle,
 * and live Cloudflare D1 authentication redirecting straight to /app.
 */

export const LOGIN_HTML = `<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>HirePath AI™ — بوابة المصادقة الآمنة</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet" />
  <style>
    :root{
      /* EXACT web/index.html Dark Enterprise Tokens */
      --bg:#0B0F19;
      --g1:rgba(37,99,235,.18);
      --g2:rgba(6,182,212,.14);
      --card:rgba(15,23,42,.82);
      --input:#020617;
      --border:rgba(51,65,85,.50);
      --text:#f8fafc;
      --soft:#cbd5e1;
      --muted:#94a3b8;
    }
    html.light{
      --bg:#f8fafc;
      --g1:rgba(37,99,235,.06);
      --g2:rgba(14,165,233,.05);
      --card:rgba(255,255,255,.94);
      --input:#ffffff;
      --border:#e2e8f0;
      --text:#0f172a;
      --soft:#334155;
      --muted:#64748b;
    }
    html.creative{
      --bg:#0d061f;
      --g1:rgba(192,38,211,.22);
      --g2:rgba(6,182,212,.20);
      --card:linear-gradient(160deg,rgba(31,16,62,.86),rgba(16,22,48,.86));
      --input:#130829;
      --border:rgba(192,132,252,.26);
    }
    *{box-sizing:border-box}
    html,body{margin:0;padding:0;min-height:100vh}
    body{
      font-family:'Cairo','Inter',system-ui,sans-serif;
      color:var(--text);
      background:
        radial-gradient(circle at 18% 12%,var(--g1),transparent 42%),
        radial-gradient(circle at 86% 85%,var(--g2),transparent 44%),
        var(--bg);
      display:flex;flex-direction:column;
    }
    html[dir="ltr"] body{font-family:'Inter','Cairo',system-ui,sans-serif}

    .topbar{
      padding:16px 24px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;
    }
    .group{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
    .btn{
      border:1px solid var(--border);background:rgba(15,23,42,.55);color:var(--text);
      padding:7px 14px;border-radius:11px;font-family:inherit;font-size:12.5px;font-weight:700;
      cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;gap:7px;transition:.16s;
    }
    html.light .btn{background:#fff}
    html.creative .btn{background:rgba(36,16,72,.7)}
    .btn:hover{border-color:#38bdf8}
    .brand{display:flex;align-items:center;gap:9px;text-decoration:none;color:var(--text)}
    .brand-ico{
      width:38px;height:38px;border-radius:12px;
      background:linear-gradient(135deg,#3b82f6,#6366f1,#06b6d4);
      display:flex;align-items:center;justify-content:center;color:#fff;font-size:18px;
      box-shadow:0 10px 24px rgba(59,130,246,.38);
    }
    .brand-name{font-family:'Inter',sans-serif;font-weight:900;font-size:18px;letter-spacing:-.2px}
    .ver-pill{
      font-family:'Inter',sans-serif;font-size:10.5px;font-weight:700;
      padding:3px 9px;border-radius:999px;
      background:rgba(56,189,248,.14);border:1px solid rgba(56,189,248,.35);color:#7dd3fc;
    }
    html.light .ver-pill{color:#0369a1}
    .theme-pills{
      display:inline-flex;background:rgba(15,23,42,.6);border:1px solid var(--border);
      border-radius:12px;padding:3px;gap:2px;
    }
    html.light .theme-pills{background:#fff}
    .theme-pills button{
      border:none;background:transparent;color:var(--muted);padding:5px 10px;border-radius:9px;
      font-family:inherit;font-size:11.5px;font-weight:700;cursor:pointer;transition:.15s;
    }
    .theme-pills button.active{background:linear-gradient(135deg,#2563eb,#06b6d4);color:#fff}
    html.creative .theme-pills button.active{background:linear-gradient(135deg,#c026d3,#7c3aed)}

    .stage{
      flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;
      padding:20px 16px 48px;text-align:center;
    }
    .sec-badge{
      display:inline-flex;align-items:center;gap:7px;padding:5px 14px;border-radius:999px;
      background:rgba(56,189,248,.10);border:1px solid rgba(56,189,248,.32);color:#7dd3fc;
      font-size:12px;font-weight:700;margin-bottom:14px;
    }
    html.light .sec-badge{color:#0369a1}
    .stage h1{margin:0;font-size:clamp(26px,3.8vw,38px);font-weight:900;color:var(--text)}
    .stage .sub{margin:8px auto 26px;max-width:440px;color:var(--muted);font-size:13.5px;line-height:1.65}

    .auth-card{
      width:100%;max-width:460px;background:var(--card);backdrop-filter:blur(16px);
      border:1px solid var(--border);border-radius:22px;padding:24px 26px;
      box-shadow:0 28px 70px rgba(0,0,0,.45);text-align:start;
    }
    .tabs{
      display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:4px;
      background:rgba(2,6,23,.45);border:1px solid var(--border);border-radius:13px;margin-bottom:18px;
    }
    html.light .tabs{background:#e2e8f0}
    .tab{
      border:none;background:transparent;color:var(--muted);padding:10px;border-radius:10px;
      font-family:inherit;font-size:13px;font-weight:800;cursor:pointer;transition:.16s;
      display:flex;align-items:center;justify-content:center;gap:6px;
    }
    .tab.active-login{background:linear-gradient(135deg,#2563eb,#0ea5e9);color:#fff}
    .tab.active-reg{background:linear-gradient(135deg,#059669,#10b981);color:#fff}

    label{display:block;font-size:12px;font-weight:700;color:var(--soft);margin:13px 0 6px}
    .field{position:relative}
    input{
      width:100%;background:var(--input);border:1px solid var(--border);border-radius:12px;
      color:var(--text);padding:12px 14px;font-family:inherit;font-size:13.5px;outline:none;transition:.15s;
    }
    input:focus{border-color:#38bdf8;box-shadow:0 0 0 3px rgba(56,189,248,.16)}
    .eye-btn{
      position:absolute;top:50%;transform:translateY(-50%);inset-inline-end:12px;
      background:none;border:none;color:var(--muted);cursor:pointer;font-size:15px;padding:2px;
    }
    .submit-btn{
      width:100%;margin-top:20px;padding:13px;border:none;border-radius:13px;
      font-family:inherit;font-size:14px;font-weight:800;color:#fff;cursor:pointer;
      transition:.16s;display:flex;align-items:center;justify-content:center;gap:8px;
    }
    .submit-btn.login{background:linear-gradient(135deg,#2563eb,#4f46e5,#0ea5e9);box-shadow:0 12px 28px rgba(37,99,235,.35)}
    .submit-btn.reg{background:linear-gradient(135deg,#059669,#10b981);box-shadow:0 12px 28px rgba(16,185,129,.32)}
    .submit-btn:hover{filter:brightness(1.07);transform:translateY(-1px)}
    .submit-btn:disabled{opacity:.6;cursor:not-allowed;transform:none}

    .err{
      margin-top:12px;padding:10px 12px;border-radius:11px;font-size:12.5px;display:none;
      background:rgba(239,68,68,.14);border:1px solid rgba(239,68,68,.42);color:#fecaca;
    }
    html.light .err{color:#b91c1c}
    .err.show{display:block}
    .ok{
      margin-top:12px;padding:10px 12px;border-radius:11px;font-size:12.5px;display:none;
      background:rgba(16,185,129,.14);border:1px solid rgba(16,185,129,.42);color:#6ee7b7;
    }
    html.light .ok{color:#047857}
    .ok.show{display:block}

    .switch-link{
      margin-top:16px;text-align:center;font-size:12.5px;color:var(--muted);
    }
    .switch-link button{background:none;border:none;color:#38bdf8;font-family:inherit;font-weight:800;cursor:pointer;font-size:12.5px}
    .copyright{text-align:center;padding:16px;font-size:11px;color:var(--muted)}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="group">
      <a href="/" class="btn" data-ar="🏠 الرئيسية" data-en="🏠 Home">🏠 الرئيسية</a>
      <a href="/" class="brand">
        <span class="brand-ico">✨</span>
        <span class="brand-name">HirePath AI™</span>
      </a>
      <span class="ver-pill">Enterprise v4.0</span>
    </div>
    <div class="group">
      <div class="theme-pills" id="theme-pills">
        <button data-t="dark" onclick="setTheme('dark')">🌙 ليلي</button>
        <button data-t="light" onclick="setTheme('light')">☀️ نهاري</button>
        <button data-t="creative" class="active" onclick="setTheme('creative')">✨ إبداعي</button>
      </div>
      <button class="btn" id="btn-lang" onclick="toggleLang()">🌐 English</button>
    </div>
  </header>

  <main class="stage">
    <div class="sec-badge" data-ar="🛡️ بوابة المصادقة الآمنة للمؤسسات" data-en="🛡️ Enterprise Secure Authentication">🛡️ بوابة المصادقة الآمنة للمؤسسات</div>
    <h1 id="head-title" data-ar="تسجيل الدخول للمنظومة" data-en="Sign In to HirePath AI™">تسجيل الدخول للمنظومة</h1>
    <p class="sub" data-ar="أدخل بيانات حسابك للوصول إلى استوديو صناعة السير الذاتية ومحلل التوافق المهني" data-en="Enter your credentials to access the executive CV studio and ATS analyzer">أدخل بيانات حسابك للوصول إلى استوديو صناعة السير الذاتية ومحلل التوافق المهني</p>

    <form class="auth-card" onsubmit="submitForm(event)">
      <div class="tabs">
        <button type="button" class="tab active-login" id="tab-login" onclick="setMode('login')" data-ar="↪ تسجيل الدخول" data-en="↪ Sign In">↪ تسجيل الدخول</button>
        <button type="button" class="tab" id="tab-reg" onclick="setMode('register')" data-ar="👤+ إنشاء حساب جديد" data-en="👤+ Create Account">👤+ إنشاء حساب جديد</button>
      </div>

      <div id="name-wrap" style="display:none">
        <label for="f-name" data-ar="الاسم الكامل *" data-en="Full Name *">الاسم الكامل *</label>
        <input id="f-name" placeholder="الاسم الكامل" />
      </div>

      <label for="f-email" data-ar="البريد الإلكتروني أو اسم المستخدم *" data-en="Email or Username *">البريد الإلكتروني أو اسم المستخدم *</label>
      <input id="f-email" type="text" required placeholder="admin@hirepath.ai" />

      <label for="f-pass" id="lbl-pass" data-ar="كلمة المرور *" data-en="Password *">كلمة المرور *</label>
      <div class="field">
        <input id="f-pass" type="password" required placeholder="••••••" />
        <button type="button" class="eye-btn" onclick="togglePass()" title="إظهار / إخفاء">👁️</button>
      </div>

      <div class="err" id="err-box"></div>
      <div class="ok" id="ok-box"></div>

      <button type="submit" class="submit-btn login" id="btn-submit">↪ تسجيل الدخول للمنظومة</button>

      <div class="switch-link" id="switch-wrap">
        <span id="switch-txt">ليس لديك حساب بعد؟</span>
        <button type="button" id="switch-btn" onclick="toggleMode()">أنشئ حساباً جديداً الآن</button>
      </div>
    </form>
    <div style="display:flex;gap:16px;flex-wrap:wrap;justify-content:center;margin-top:18px;font-size:11.5px;color:var(--muted);font-weight:700">
      <span>🔒 تشفير PBKDF2-SHA256</span>
      <span>🛡️ اتصال HTTPS آمن</span>
      <span>⚡ Cloudflare Edge D1</span>
    </div>
  </main>

  <footer class="copyright">© 2026 HirePath AI™ — جميع حقوق الملكية والتطوير محفوظة لـ د. م. محمود محمد محمود البرام</footer>

<script>
let mode = 'login', lang = 'ar';

function setTheme(t){
  document.documentElement.classList.remove('light','creative');
  if (t==='light') document.documentElement.classList.add('light');
  if (t==='creative') document.documentElement.classList.add('creative');
  localStorage.setItem('hp_cf_theme', t);
  document.querySelectorAll('#theme-pills button').forEach(b => b.classList.toggle('active', b.dataset.t === t));
}
function toggleLang(){
  lang = lang==='ar'?'en':'ar';
  document.documentElement.dir = lang==='ar'?'rtl':'ltr';
  document.documentElement.lang = lang;
  document.getElementById('btn-lang').textContent = lang==='ar'?'🌐 English':'🌐 عربي';
  document.querySelectorAll('[data-ar]').forEach(el => { el.textContent = el.getAttribute('data-'+lang); });
  setMode(mode);
}
function togglePass(){
  const inp = document.getElementById('f-pass');
  inp.type = inp.type==='password' ? 'text' : 'password';
}
function setMode(m){
  mode = m;
  const isReg = m==='register';
  document.getElementById('name-wrap').style.display = isReg ? 'block' : 'none';
  document.getElementById('tab-login').className = 'tab' + (!isReg ? ' active-login' : '');
  document.getElementById('tab-reg').className = 'tab' + (isReg ? ' active-reg' : '');
  const btn = document.getElementById('btn-submit');
  btn.className = 'submit-btn ' + (isReg ? 'reg' : 'login');
  if (lang==='ar'){
    btn.textContent = isReg ? '👤+ إنشاء الحساب والدخول للمنصة' : '↪ تسجيل الدخول للمنظومة';
    document.getElementById('lbl-pass').textContent = isReg ? 'كلمة المرور (6 أحرف فأكثر) *' : 'كلمة المرور *';
    document.getElementById('switch-txt').textContent = isReg ? 'لديك حساب بالفعل؟' : 'ليس لديك حساب بعد؟';
    document.getElementById('switch-btn').textContent = isReg ? 'سجّل الدخول الآن' : 'أنشئ حساباً جديداً الآن';
  } else {
    btn.textContent = isReg ? '👤+ Create Account & Enter' : '↪ Sign In to Platform';
    document.getElementById('lbl-pass').textContent = isReg ? 'Password (6+ chars) *' : 'Password *';
    document.getElementById('switch-txt').textContent = isReg ? 'Already have an account?' : 'No account yet?';
    document.getElementById('switch-btn').textContent = isReg ? 'Sign In Now' : 'Create One Now';
  }
  document.getElementById('err-box').classList.remove('show');
}
function toggleMode(){ setMode(mode==='login'?'register':'login'); }

async function submitForm(e){
  e.preventDefault();
  const err = document.getElementById('err-box');
  const ok = document.getElementById('ok-box');
  const btn = document.getElementById('btn-submit');
  err.classList.remove('show'); ok.classList.remove('show');
  btn.disabled = true;

  try {
    const payload = {
      email: document.getElementById('f-email').value.trim(),
      password: document.getElementById('f-pass').value,
      full_name: document.getElementById('f-name').value.trim(),
    };
    const r = await fetch(mode==='login'?'/api/auth/login':'/api/auth/register', {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify(payload),
    });
    const d = await r.json().catch(()=>({}));
    if (!r.ok) {
      err.textContent = d.detail || 'بيانات الدخول غير صحيحة.';
      err.classList.add('show');
      return;
    }
    if (d.token) localStorage.setItem('hp_cf_token', d.token);
    ok.textContent = mode==='login' ? '✅ تم تسجيل الدخول! جارٍ فتح المنصة...' : '✅ تم إنشاء الحساب بنجاح! جارٍ فتح المنصة...';
    ok.classList.add('show');
    setTimeout(() => { window.location.href = '/app'; }, 450);
  } catch {
    err.textContent = 'تعذر الاتصال بالخادم، حاول مرة أخرى.';
    err.classList.add('show');
  } finally {
    btn.disabled = false;
  }
}

// Init
const savedTheme = localStorage.getItem('hp_cf_theme') || 'creative';
setTheme(savedTheme);
const params = new URLSearchParams(window.location.search);
if (params.get('mode') === 'register') setMode('register');
</script>
</body>
</html>`;
