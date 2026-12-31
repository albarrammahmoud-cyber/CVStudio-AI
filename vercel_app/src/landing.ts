/**
 * HirePath AI™ — Flagship Executive Landing Page (Cloudflare Workers)
 * Matches the original Railway landing page layout 1:1:
 * Topbar (Brand + Enterprise v4.0, 5 nav links, 3-icon theme switcher, Lang, Login, Get Started)
 * 2-Column Hero (Arabic gradient headline + Live Outputs Card with ATS 96%+)
 * Sections: Tools -> Before/After -> Free Quick Check -> About -> Contact (D1) -> Footer
 */

export const LANDING_HTML = `<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>HirePath AI™ — Enterprise ATS &amp; Career Intelligence Platform</title>
  <meta name="description" content="أول استوديو ذكاء اصطناعي ثنائي اللغة يُنتج 4 نسخ سيرة ذاتية، يفحص ويخصص ملفك لـ ATS، ويجهزك للانترفيو بخبرة 25 عاماً." />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet" />
  <style>
    :root{
      /* EXACT web/index.html Dark Enterprise Tokens */
      --bg:#0B0F19;
      --g1:rgba(37,99,235,.16);
      --g2:rgba(6,182,212,.12);
      --nav:rgba(15,23,42,.92);
      --card:rgba(15,23,42,.82);
      --card2:#020617;
      --border:rgba(51,65,85,.50);
      --text:#f8fafc;
      --soft:#cbd5e1;
      --muted:#94a3b8;
    }
    html.light{
      --bg:#f8fafc;
      --g1:rgba(37,99,235,.06);
      --g2:rgba(14,165,233,.05);
      --nav:rgba(255,255,255,.95);
      --card:rgba(255,255,255,.94);
      --card2:#f8fafc;
      --border:#e2e8f0;
      --text:#0f172a;
      --soft:#334155;
      --muted:#64748b;
    }
    html.creative{
      --bg:#0d061f;
      --g1:rgba(192,38,211,.22);
      --g2:rgba(6,182,212,.20);
      --nav:rgba(20,10,44,.90);
      --card:linear-gradient(160deg,rgba(31,16,62,.86),rgba(16,22,48,.86));
      --card2:#130829;
      --border:rgba(192,132,252,.26);
    }
    *{box-sizing:border-box}
    html{scroll-behavior:smooth}
    body{
      margin:0;font-family:'Cairo','Inter',system-ui,sans-serif;color:var(--text);min-height:100vh;
      background:
        radial-gradient(circle at 12% 20%,var(--g1),transparent 38%),
        radial-gradient(circle at 86% 10%,var(--g2),transparent 36%),
        var(--bg);
    }
    html[dir="ltr"] body{font-family:'Inter','Cairo',system-ui,sans-serif}
    a{color:inherit;text-decoration:none}

    /* Navbar */
    .nav{
      position:sticky;top:0;z-index:50;background:var(--nav);backdrop-filter:blur(14px);
      border-bottom:1px solid var(--border);padding:12px 24px;
    }
    .nav-inner{max-width:1280px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
    .brand-group{display:flex;align-items:center;gap:10px}
    .brand-ico{
      width:38px;height:38px;border-radius:12px;flex-shrink:0;
      background:linear-gradient(135deg,#3b82f6,#6366f1,#06b6d4);
      display:flex;align-items:center;justify-content:center;color:#fff;font-size:18px;
      box-shadow:0 8px 22px rgba(59,130,246,.36);
    }
    .brand-name{font-family:'Inter',sans-serif;font-weight:900;font-size:18px;letter-spacing:-.2px;color:var(--text)}
    .ver-pill{
      font-family:'Inter',sans-serif;font-size:10.5px;font-weight:700;padding:3px 9px;border-radius:999px;
      background:rgba(37,99,235,.16);border:1px solid rgba(59,130,246,.38);color:#60a5fa;
    }
    html.light .ver-pill{color:#1d4ed8}

    .nav-links{display:flex;align-items:center;gap:20px;font-size:13px;font-weight:700;color:var(--soft)}
    .nav-links a:hover{color:var(--text)}
    @media(max-width:980px){.nav-links{display:none}}

    .nav-actions{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
    .theme-pills{
      display:inline-flex;align-items:center;background:rgba(15,23,42,.55);border:1px solid var(--border);
      border-radius:999px;padding:3px;gap:2px;
    }
    html.light .theme-pills{background:#f1f5f9}
    .theme-pills button{
      border:none;background:transparent;color:var(--muted);width:28px;height:26px;border-radius:999px;
      cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:13px;transition:.15s;
    }
    .theme-pills button.active{background:rgba(56,189,248,.2);color:#38bdf8;box-shadow:inset 0 0 0 1px rgba(56,189,248,.4)}
    .btn{
      display:inline-flex;align-items:center;justify-content:center;gap:7px;cursor:pointer;
      padding:7px 14px;border-radius:11px;font-family:inherit;font-size:12.5px;font-weight:700;
      border:1px solid var(--border);background:rgba(15,23,42,.65);color:var(--text);transition:.16s;
    }
    html.light .btn{background:#fff}
    .btn:hover{border-color:rgba(56,189,248,.5);transform:translateY(-1px)}
    .btn-primary{
      background:linear-gradient(135deg,#2563eb,#4f46e5,#0ea5e9);border-color:transparent;color:#fff;
      box-shadow:0 8px 22px rgba(37,99,235,.32);
    }
    .btn-cyan{
      background:linear-gradient(135deg,#0ea5e9,#06b6d4,#10b981);border-color:transparent;color:#031525;
      font-weight:900;box-shadow:0 12px 30px rgba(6,182,212,.32);
    }
    .btn-lg{padding:13px 26px;font-size:14.5px;border-radius:14px}

    .container{max-width:1260px;margin:0 auto;padding:0 24px}

    /* Two-Column Executive Hero */
    .hero{
      padding:62px 0 68px;display:grid;grid-template-columns:1.18fr .88fr;gap:46px;align-items:center;
    }
    @media(max-width:960px){.hero{grid-template-columns:1fr;padding:38px 0 46px;gap:28px}}
    .hero-badge{
      display:inline-flex;align-items:center;gap:8px;padding:6px 15px;border-radius:999px;
      background:rgba(14,165,233,.10);border:1px solid rgba(56,189,248,.32);color:#7dd3fc;
      font-size:12px;font-weight:700;margin-bottom:20px;
    }
    html.light .hero-badge{color:#0369a1}
    .hero h1{
      margin:0;font-size:clamp(34px,4.5vw,56px);font-weight:900;line-height:1.18;letter-spacing:-.5px;color:var(--text);
    }
    .hero h1 .grad{
      display:block;
      background:linear-gradient(90deg,#22d3ee 0%,#34d399 60%,#38bdf8 100%);
      -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
    }
    html.creative .hero h1 .grad{background:linear-gradient(90deg,#f472b6,#c084fc,#22d3ee);-webkit-background-clip:text;background-clip:text}
    .hero-sub{margin:20px 0 0;font-size:15.5px;line-height:1.78;color:var(--soft);max-width:600px}
    .hero-ctas{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin-top:28px}
    .trust-row{display:flex;align-items:center;gap:18px;flex-wrap:wrap;margin-top:26px;font-size:12px;font-weight:700;color:var(--muted)}
    .trust-row span{display:inline-flex;align-items:center;gap:6px}

    /* Live Outputs Preview Card */
    .preview-card{
      background:var(--card);backdrop-filter:blur(12px);border:1px solid var(--border);
      border-radius:22px;padding:20px;box-shadow:0 28px 70px rgba(0,0,0,.42);
    }
    .preview-head{
      display:flex;align-items:center;justify-content:space-between;gap:10px;
      padding-bottom:14px;margin-bottom:14px;border-bottom:1px solid var(--border);
    }
    .preview-head strong{font-size:13.5px;display:flex;align-items:center;gap:7px}
    .ats-pill{
      font-family:'Inter',sans-serif;font-size:11px;font-weight:800;padding:4px 10px;border-radius:999px;
      background:rgba(16,185,129,.16);border:1px solid rgba(16,185,129,.4);color:#34d399;
    }
    .out-row{
      display:flex;align-items:center;gap:14px;background:var(--card2);
      border:1px solid var(--border);border-radius:15px;padding:15px 16px;margin-bottom:11px;
      transition:.16s;
    }
    .out-row:last-child{margin-bottom:0}
    .out-row:hover{border-color:rgba(56,189,248,.4)}
    .out-badge{
      width:44px;height:36px;border-radius:10px;flex-shrink:0;font-family:'Inter',sans-serif;
      font-weight:900;font-size:11.5px;display:flex;align-items:center;justify-content:center;
    }
    .ob-cv{background:rgba(59,130,246,.18);color:#60a5fa;border:1px solid rgba(59,130,246,.35)}
    .ob-ats{background:rgba(16,185,129,.18);color:#34d399;border:1px solid rgba(16,185,129,.35)}
    .ob-hr{background:rgba(168,85,247,.18);color:#c084fc;border:1px solid rgba(168,85,247,.35)}
    .out-row strong{display:block;font-size:13.5px;color:var(--text)}
    .out-row small{display:block;font-size:11.5px;color:var(--muted);margin-top:2px}

    /* Below-the-fold sections */
    section.blk{padding:52px 0;border-top:1px solid var(--border)}
    .sec-head{text-align:center;margin-bottom:28px}
    .sec-tag{display:inline-block;font-size:11.5px;font-weight:800;color:#38bdf8;background:rgba(56,189,248,.12);border:1px solid rgba(56,189,248,.3);padding:4px 12px;border-radius:999px;margin-bottom:8px}
    .sec-head h2{margin:0;font-size:clamp(24px,3vw,34px);font-weight:900;color:var(--text)}
    .sec-head p{margin:8px auto 0;max-width:650px;color:var(--muted);font-size:14px}

    .grid-tools{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px}
    .tool-card{background:var(--card);border:1px solid var(--border);border-radius:18px;padding:22px;transition:.18s;display:flex;flex-direction:column;gap:8px}
    .tool-card:hover{border-color:rgba(56,189,248,.48);transform:translateY(-3px)}
    .tool-ico{font-size:26px}
    .tool-card h3{margin:0;font-size:16px;font-weight:800}
    .tool-card p{margin:0;font-size:13px;color:var(--soft);line-height:1.65}

    .compare{display:grid;grid-template-columns:1fr 1fr;gap:18px}
    @media(max-width:780px){.compare{grid-template-columns:1fr}}
    .cmp-box{border-radius:20px;padding:24px;border:1px solid var(--border)}
    .cmp-bad{background:rgba(127,29,29,.16);border-color:rgba(239,68,68,.35)}
    .cmp-good{background:rgba(6,78,59,.20);border-color:rgba(16,185,129,.42)}
    .cmp-box h3{margin:0 0 12px;font-size:18px}
    .cmp-box ul{margin:0;padding-inline-start:20px;line-height:1.95;font-size:13.5px;color:var(--soft)}

    .grader-card,.contact-card{background:var(--card);border:1px solid var(--border);border-radius:22px;padding:28px;max-width:780px;margin:0 auto}
    .about-card{background:var(--card);border:1px solid var(--border);border-radius:22px;padding:30px;display:grid;grid-template-columns:1.3fr 1fr;gap:24px;align-items:center}
    @media(max-width:860px){.about-card{grid-template-columns:1fr}}
    label{display:block;font-size:12px;font-weight:700;color:var(--soft);margin:12px 0 5px}
    input,textarea{width:100%;background:var(--card2);border:1px solid var(--border);border-radius:11px;color:var(--text);padding:11px 13px;font-family:inherit;font-size:13px;outline:none}
    input:focus,textarea:focus{border-color:#38bdf8}
    .row2{display:grid;grid-template-columns:1fr 1fr;gap:12px}
    @media(max-width:600px){.row2{grid-template-columns:1fr}}
    .msg-ok{margin-top:12px;padding:10px 14px;border-radius:11px;background:rgba(16,185,129,.16);border:1px solid rgba(16,185,129,.4);color:#34d399;font-size:13px;display:none}
    .msg-ok.show{display:block}
    .grader-res{margin-top:14px;padding:16px;border-radius:14px;background:var(--card2);border:1px solid var(--border);display:none}
    .grader-res.show{display:block}

    footer{border-top:1px solid var(--border);padding:26px 22px;text-align:center;color:var(--muted);font-size:12.5px}
    .foot-links{display:flex;justify-content:center;gap:18px;flex-wrap:wrap;margin-bottom:10px;font-weight:700;color:var(--soft)}
  </style>
</head>
<body>
  <header class="nav">
    <div class="nav-inner">
      <a href="/" class="brand-group">
        <span class="brand-ico">✨</span>
        <span class="brand-name">HirePath AI™</span>
        <span class="ver-pill">Enterprise v4.0</span>
      </a>

      <nav class="nav-links">
        <a href="#tools" data-ar="الأدوات والقدرات" data-en="Tools">الأدوات والقدرات</a>
        <a href="#before-after" data-ar="قبل وبعد" data-en="Before & After">قبل وبعد</a>
        <a href="#quick-grader" data-ar="فحص مجاني" data-en="Free Check">فحص مجاني</a>
        <a href="#about" data-ar="من نحن" data-en="About">من نحن</a>
        <a href="#contact" data-ar="تواصل معنا" data-en="Contact">تواصل معنا</a>
      </nav>

      <div class="nav-actions">
        <div class="theme-pills" id="theme-pills">
          <button data-t="dark" class="active" onclick="setTheme('dark')" title="ليلي">🌙</button>
          <button data-t="light" onclick="setTheme('light')" title="نهاري">☀️</button>
          <button data-t="creative" onclick="setTheme('creative')" title="إبداعي">🎨</button>
        </div>
        <button class="btn" id="btn-lang" onclick="toggleLang()">🌐 English</button>
        <a href="/login" class="btn" data-ar="تسجيل الدخول" data-en="Sign In">تسجيل الدخول</a>
        <a href="/login?mode=register" class="btn btn-primary" data-ar="ابدأ الآن" data-en="Get Started">ابدأ الآن</a>
      </div>
    </div>
  </header>

  <main class="container">
    <!-- 2-Column Executive Hero -->
    <section class="hero">
      <div>
        <div class="hero-badge" data-ar="⚡ منظومة الهندسة المهنية التنفيذية — HirePath AI™" data-en="⚡ Executive Career Intelligence — HirePath AI™">⚡ منظومة الهندسة المهنية التنفيذية — HirePath AI™</div>
        <h1>
          <span data-ar="لا ترسل سيرة ذاتية عشوائية بعد اليوم." data-en="Stop Sending Generic Resumes Today.">لا ترسل سيرة ذاتية عشوائية بعد اليوم.</span>
          <span class="grad" data-ar="هندس ملفك الوظيفي لتتصدّر قوائم الاختيار." data-en="Architect Your Career to Top Shortlists.">هندس ملفك الوظيفي لتتصدّر قوائم الاختيار.</span>
        </h1>
        <p class="hero-sub" data-ar="أول استوديو ذكاء اصطناعي ثنائي اللغة يُنتج 4 نسخ سيرة ذاتية (Word و Vector PDF)، يفحص ويُخصّص ملفك في 6 مخرجات متوافقة مع ATS، ويُجهّزك للانترفيو بمحاكاة فورية وخبرة 25 عاماً في التوظيف التنفيذي." data-en="The first bilingual AI career studio producing 4 resume editions (Word & Vector PDF), full ATS gap tailoring across 6 deliverables, and instant STAR interview coaching.">أول استوديو ذكاء اصطناعي ثنائي اللغة يُنتج 4 نسخ سيرة ذاتية (Word و Vector PDF)، يفحص ويُخصّص ملفك في 6 مخرجات متوافقة مع ATS، ويُجهّزك للانترفيو بمحاكاة فورية وخبرة 25 عاماً في التوظيف التنفيذي.</p>

        <div class="hero-ctas">
          <a href="/login?mode=register" class="btn btn-cyan btn-lg" data-ar="أنشئ ملفك التنفيذي الآن ←" data-en="Build Your Executive Profile →">أنشئ ملفك التنفيذي الآن ←</a>
          <a href="#tools" class="btn btn-lg" data-ar="استعرض المحركات الـ 6" data-en="Explore All Engines">استعرض المحركات الـ 6</a>
        </div>

        <div class="trust-row">
          <span data-ar="✅ تسجيل بدون بطاقة ائتمان" data-en="✅ No credit card required">✅ تسجيل بدون بطاقة ائتمان</span>
          <span data-ar="🛡️ حفظ خاص ومشفر لمخرجاتك" data-en="🛡️ Encrypted private storage">🛡️ حفظ خاص ومشفر لمخرجاتك</span>
          <span data-ar="📄 تصدير فوري PDF & Word" data-en="📄 Instant PDF & Word export">📄 تصدير فوري PDF &amp; Word</span>
        </div>
      </div>

      <aside class="preview-card">
        <div class="preview-head">
          <strong data-ar="⚙️ نظرة حية على مخرجات المنصة" data-en="⚙️ Live Platform Deliverables">⚙️ نظرة حية على مخرجات المنصة</strong>
          <span class="ats-pill">ATS 96%+</span>
        </div>
        <a href="/app" class="out-row">
          <span class="out-badge ob-cv">CV</span>
          <div>
            <strong data-ar="4 نسخ سيرة ذاتية احترافية" data-en="4 Executive CV Editions">4 نسخ سيرة ذاتية احترافية</strong>
            <small data-ar="عربي + إنجليزي (Vector PDF و Word)" data-en="Arabic + English (Vector PDF & Word)">عربي + إنجليزي (Vector PDF و Word)</small>
          </div>
        </a>
        <a href="/app" class="out-row">
          <span class="out-badge ob-ats">ATS</span>
          <div>
            <strong data-ar="تخصيص السيرة وسد الفجوات بـ 6 ملفات" data-en="ATS Tailoring & Gap Audit">تخصيص السيرة وسد الفجوات بـ 6 ملفات</strong>
            <small data-ar="مطابقة فورية مع الوصف الوظيفي المستهدف" data-en="Instant match against target job descriptions">مطابقة فورية مع الوصف الوظيفي المستهدف</small>
          </div>
        </a>
        <a href="/app" class="out-row">
          <span class="out-badge ob-hr">HR</span>
          <div>
            <strong data-ar="التجهيز للانترفيو + محاكي الإجابات" data-en="Interview Prep & Answer Coach">التجهيز للانترفيو + محاكي الإجابات</strong>
            <small data-ar="أسئلة STAR + تفاوض + ملفا PDF عربي وإنجليزي" data-en="STAR answers + negotiation + bilingual PDF">أسئلة STAR + تفاوض + ملفا PDF عربي وإنجليزي</small>
          </div>
        </a>
      </aside>
    </section>

    <!-- Tools -->
    <section id="tools" class="blk">
      <div class="sec-head">
        <span class="sec-tag">الأدوات والقدرات</span>
        <h2>المحركات الذكية لبناء ملفك المهني المتكامل</h2>
        <p>كل أداة تعمل على سحابة Cloudflare العالمية بسرعة فائقة وحماية كاملة لبياناتك.</p>
      </div>
      <div class="grid-tools">
        <a href="/login" class="tool-card"><div class="tool-ico">📄</div><h3>استوديو السير الذاتية التنفيذية</h3><p>رفع PDF/Word أو استطلاع مهني منظم وتصدير فوري بصيغتي Vector PDF وWord بقوالب ATS عالمية.</p></a>
        <a href="/login" class="tool-card"><div class="tool-ico">🎯</div><h3>محلل التوافق وسحابة الكلمات (ATS)</h3><p>قياس نسبة المطابقة مع إعلان الوظيفة واستخراج الكلمات المفتاحية المتطابقة والناقصة.</p></a>
        <a href="/login" class="tool-card"><div class="tool-ico">✉️</div><h3>مولّد خطابات التقديم</h3><p>صياغة خطاب تقديم تنفيذي مخصص للشركة والوظيفة باللغة العربية أو الإنجليزية.</p></a>
        <a href="/login" class="tool-card"><div class="tool-ico">💼</div><h3>محسّن ملف LinkedIn الشامل</h3><p>3 عناوين SEO احترافية وقسم نبذة عني ومهارات مخصصة لرفع ظهورك أمام مسؤولي التوظيف.</p></a>
        <a href="/login" class="tool-card"><div class="tool-ico">🔍</div><h3>فرص العمل المتوافقة (AI)</h3><p>ترشيح أفضل المسميات الوظيفية المطابقة لخبرتك مع روابط بحث مباشرة على LinkedIn وWuzzuf.</p></a>
        <a href="/login" class="tool-card"><div class="tool-ico">🎤</div><h3>التجهيز للانترفيو + البورتفوليو الحي</h3><p>أسئلة HR وفنية بإجابات STAR نموذجية وموقع بورتفوليو شخصي متاح على رابط عام مجاني.</p></a>
      </div>
    </section>

    <!-- Before / After -->
    <section id="before-after" class="blk">
      <div class="sec-head">
        <span class="sec-tag">قبل وبعد</span>
        <h2>الفرق الواضح بين السيرة التقليدية وHirePath AI™</h2>
      </div>
      <div class="compare">
        <div class="cmp-box cmp-bad">
          <h3>❌ قبل HirePath AI™</h3>
          <ul>
            <li>تنسيق عشوائي يُرفض آلياً داخل أنظمة الفحص ATS.</li>
            <li>وصف واجبات مكررة بدون أرقام أو إنجازات قيادية.</li>
            <li>غياب الكلمات المفتاحية للوظيفة المستهدفة.</li>
            <li>لا يوجد خطاب تقديم أو بورتفوليو أو تحضير للمقابلة.</li>
          </ul>
        </div>
        <div class="cmp-box cmp-good">
          <h3>✅ بعد HirePath AI™</h3>
          <ul>
            <li>هيكلة فيكتورية قياسية تحقق توافقاً يصل إلى +96% مع ATS.</li>
            <li>صياغة تنفيذية احترافية تُبرز الأثر الحقيقي لخبراتك.</li>
            <li>مطابقة دقيقة مع الوصف الوظيفي وسد الفجوات فوراً.</li>
            <li>منظومة متكاملة من السيرة الذاتية حتى المقابلة الشخصية.</li>
          </ul>
        </div>
      </div>
    </section>

    <!-- Free Quick Grader -->
    <section id="quick-grader" class="blk">
      <div class="sec-head">
        <span class="sec-tag">فحص مجاني فوري</span>
        <h2>اختبر جاهزية سيرتك الذاتية الآن في ثوانٍ</h2>
        <p>الصق ملخص سيرتك الذاتية لتقييم سريع وفوري داخل متصفحك بدون تسجيل دخول.</p>
      </div>
      <div class="grader-card">
        <textarea id="qg-text" rows="4" placeholder="الصق نبذة عن خبراتك ومهاراتك ومؤهلاتك هنا..."></textarea>
        <button class="btn btn-cyan" style="width:100%;margin-top:12px;padding:12px" onclick="runQuickGrade()">🔍 فحص الجاهزية الفوري مجاناً</button>
        <div class="grader-res" id="qg-res"></div>
      </div>
    </section>

    <!-- About -->
    <section id="about" class="blk">
      <div class="about-card">
        <div>
          <span class="sec-tag">من نحن</span>
          <h2 style="margin:6px 0 12px;font-size:28px;font-weight:900">تطوير وملكية د. م. محمود محمد محمود البرام</h2>
          <p style="color:var(--soft);line-height:1.8;font-size:14px;margin:0">منظومة عربية وعالمية تجمع بين هندسة التوظيف الاحترافي والذكاء الاصطناعي التوليدي لرفع فرص القبول في الشركات الكبرى وأسواق الخليج وأوروبا والعمل عن بُعد.</p>
          <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:16px">
            <a href="https://chat.whatsapp.com/HtidfHouVGc5OdvkDKW90f" target="_blank" class="btn">💬 جروب الواتساب</a>
            <a href="https://whatsapp.com/channel/0029VbElp50Ae5VicBlcax2u" target="_blank" class="btn">📢 قناة الواتساب</a>
            <a href="https://www.linkedin.com/in/mahmoud-elbarram-1b4894105" target="_blank" class="btn">💼 LinkedIn</a>
          </div>
        </div>
        <div style="background:var(--card2);border:1px solid var(--border);border-radius:18px;padding:24px;text-align:center">
          <div style="font-size:38px;margin-bottom:8px">🏆</div>
          <h3 style="margin:0 0 6px">جاهز للمنافسة العالمية</h3>
          <p style="color:var(--muted);font-size:13px;margin:0 0 16px">سيرة ذاتية تنفيذية متكاملة خلال دقائق بدون خبرة تصميم.</p>
          <a href="/login?mode=register" class="btn btn-primary" style="width:100%">ابدأ حسابك المجاني الآن</a>
        </div>
      </div>
    </section>

    <!-- Contact -->
    <section id="contact" class="blk">
      <div class="sec-head">
        <span class="sec-tag">تواصل معنا</span>
        <h2>استفسار عن الباقات أو الدعم الفني؟</h2>
      </div>
      <form class="contact-card" id="contact-form" onsubmit="sendContact(event)">
        <div class="row2">
          <div><label>الاسم الكامل</label><input id="c-name" required placeholder="أدخل اسمك الكامل" /></div>
          <div><label>البريد الإلكتروني</label><input id="c-email" type="email" required placeholder="name@example.com" /></div>
        </div>
        <label>الموضوع</label>
        <input id="c-sub" placeholder="استفسار عن الباقات / دعم فني / شراكة شركات" />
        <label>رسالتك</label>
        <textarea id="c-msg" rows="4" required placeholder="اكتب رسالتك بالتفصيل..."></textarea>
        <button type="submit" class="btn btn-primary btn-lg" id="c-btn" style="width:100%;margin-top:16px">📨 إرسال الرسالة</button>
        <div class="msg-ok" id="c-ok">✅ تم إرسال رسالتك وحفظها بنجاح!</div>
      </form>
    </section>
  </main>

  <footer>
    <div class="foot-links">
      <a href="/">الرئيسية</a>
      <a href="/login">تسجيل الدخول</a>
      <a href="/app">لوحة المنصة</a>
      <a href="#tools">الأدوات والقدرات</a>
      <a href="#contact">تواصل معنا</a>
    </div>
    <div>© 2026 HirePath AI™ — جميع حقوق الملكية والتطوير محفوظة لـ د. م. محمود محمد محمود البرام</div>
  </footer>

<script>
let lang = 'ar';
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
}
function runQuickGrade(){
  const t = (document.getElementById('qg-text').value || '').trim();
  const box = document.getElementById('qg-res');
  if (t.length < 30){ box.className='grader-res show'; box.innerHTML='⚠️ أدخل نصاً أطول قليلاً (30 حرفاً على الأقل) للحصول على تقييم دقيق.'; return; }
  let score = 42;
  const tips = [];
  if (/[\\w.-]+@[\\w.-]+\\.\\w+/.test(t)) score += 10; else tips.push('أضف بريداً إلكترونياً واضحاً للتواصل.');
  if (/\\d+%|\\d+\\+|\\b\\d{4}\\b/.test(t)) score += 15; else tips.push('أضف أرقاماً وإنجازات قابلة للقياس (نسب % أو سنوات خبرة).');
  if (/linkedin/i.test(t)) score += 8; else tips.push('أضف رابط حساب LinkedIn الاحترافي.');
  if (t.length > 350) score += 15; else tips.push('وسّع وصف الخبرات والمشاريع والمهارات التقنية.');
  if (/skill|مهار|cert|شهاد|pmp|ccna|python|aws|sql/i.test(t)) score += 10; else tips.push('أبرز قسم المهارات والشهادات الاحترافية.');
  score = Math.min(96, score);
  box.className='grader-res show';
  box.innerHTML = '<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px"><strong>نتيجة الفحص المبدئي السريع:</strong><span class="ats-pill" style="font-size:15px">'+score+'%</span></div>' +
    (tips.length ? '<ul style="margin:10px 0 0;padding-inline-start:18px;font-size:12.5px;color:var(--soft)">'+tips.map(x=>'<li>'+x+'</li>').join('')+'</ul>' : '<p style="margin:8px 0 0;color:#34d399;font-size:13px">ممتاز! أساس سيرتك الذاتية قوي — أدخله داخل الاستوديو لرفعه إلى 96%+.</p>') +
    '<div style="margin-top:12px"><a href="/login?mode=register" class="btn btn-primary">🚀 طوّر سيرتك الذاتية الآن داخل المنصة</a></div>';
}
async function sendContact(e){
  e.preventDefault();
  const btn = document.getElementById('c-btn'), ok = document.getElementById('c-ok');
  ok.classList.remove('show'); btn.disabled = true;
  try{
    const r = await fetch('/api/contact', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({
        name: document.getElementById('c-name').value.trim(),
        email: document.getElementById('c-email').value.trim(),
        subject: document.getElementById('c-sub').value.trim(),
        message: document.getElementById('c-msg').value.trim(),
      })
    });
    if(r.ok){ ok.classList.add('show'); document.getElementById('contact-form').reset(); }
    else alert('تعذر الإرسال، حاول مرة أخرى.');
  } finally { btn.disabled = false; }
}
setTheme(localStorage.getItem('hp_cf_theme') || 'dark');
</script>
</body>
</html>`;
