/**
 * HirePath AI™ — Flagship Executive Landing Page (Cloudflare Workers)
 * Mirrors the original Railway #landing-view sections:
 * Hero -> Smart Tools (7 Studios) -> Before/After -> About -> Contact Form (D1) -> Footer
 */

export const LANDING_HTML = `<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>HirePath AI™ — منصة صناعة السير الذاتية التنفيذية والذكاء المهني</title>
  <meta name="description" content="منصة HirePath AI™ المتكاملة لصناعة السير الذاتية التنفيذية المتوافقة مع ATS، تحليل التوافق، خطابات التقديم، تحسين LinkedIn، مطابقة الوظائف، التحضير للانترفيو، ومواقع البورتفوليو الحية." />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet" />
  <style>
    :root{
      --bg:#060b18;--card:rgba(15,23,42,.86);--card2:#0e1930;--border:rgba(148,163,184,.18);
      --text:#f1f5f9;--soft:#cbd5e1;--muted:#94a3b8;--accent:#38bdf8;--ok:#10b981;--warn:#f59e0b;
    }
    *{box-sizing:border-box}
    html{scroll-behavior:smooth}
    body{
      margin:0;font-family:'Cairo','Inter',system-ui,sans-serif;color:var(--text);min-height:100vh;
      background:
        radial-gradient(circle at 15% 6%,rgba(37,99,235,.22),transparent 36%),
        radial-gradient(circle at 88% 12%,rgba(6,182,212,.16),transparent 34%),
        var(--bg);
    }
    a{color:inherit;text-decoration:none}
    .nav{
      position:sticky;top:0;z-index:40;background:rgba(6,11,24,.84);backdrop-filter:blur(14px);
      border-bottom:1px solid var(--border);padding:13px 22px;
    }
    .nav-inner{max-width:1220px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
    .brand{display:flex;align-items:center;gap:11px}
    .brand-icon{
      width:40px;height:40px;border-radius:12px;
      background:linear-gradient(135deg,#2563eb,#4f46e5,#06b6d4);
      display:flex;align-items:center;justify-content:center;color:#fff;font-weight:900;font-size:18px;
      box-shadow:0 10px 24px rgba(37,99,235,.35);
    }
    .brand-name{font-family:'Inter',sans-serif;font-weight:800;font-size:18px;color:#fff;line-height:1.1}
    .brand-sub{font-size:10px;color:var(--muted);font-weight:600}
    .nav-links{display:flex;align-items:center;gap:18px;font-size:13px;font-weight:700;color:var(--soft)}
    .nav-links a:hover{color:#fff}
    @media(max-width:820px){.nav-links{display:none}}
    .btn{
      display:inline-flex;align-items:center;justify-content:center;gap:7px;cursor:pointer;
      padding:9px 16px;border-radius:11px;font-family:inherit;font-size:13px;font-weight:800;
      border:1px solid var(--border);background:#17223b;color:#fff;transition:.16s;
    }
    .btn:hover{border-color:rgba(56,189,248,.5);transform:translateY(-1px)}
    .btn-primary{background:linear-gradient(135deg,#2563eb,#4f46e5,#0ea5e9);border-color:transparent;box-shadow:0 12px 28px rgba(37,99,235,.35)}
    .btn-primary:hover{filter:brightness(1.08)}
    .btn-gold{background:linear-gradient(135deg,rgba(245,158,11,.22),rgba(217,119,6,.12));border-color:rgba(245,158,11,.5);color:#fcd34d}
    .btn-lg{padding:13px 24px;font-size:14.5px;border-radius:14px}

    .container{max-width:1220px;margin:0 auto;padding:0 22px}
    .hero{padding:64px 0 46px;text-align:center}
    .pill{
      display:inline-flex;align-items:center;gap:8px;padding:6px 15px;border-radius:999px;
      background:rgba(16,185,129,.12);border:1px solid rgba(16,185,129,.35);color:#6ee7b7;
      font-size:12px;font-weight:700;margin-bottom:16px;
    }
    .hero h1{
      margin:0 auto;max-width:900px;font-size:clamp(30px,4.8vw,54px);font-weight:900;line-height:1.22;
      background:linear-gradient(135deg,#fff 10%,#93c5fd 52%,#38bdf8 100%);
      -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
    }
    .hero p{margin:16px auto 0;max-width:740px;font-size:15.5px;line-height:1.75;color:var(--soft)}
    .hero-ctas{display:flex;justify-content:center;gap:12px;flex-wrap:wrap;margin-top:26px}
    .stats{
      display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:40px auto 0;max-width:920px;
    }
    @media(max-width:720px){.stats{grid-template-columns:repeat(2,1fr)}}
    .stat{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:18px 12px}
    .stat strong{display:block;font-family:'Inter',sans-serif;font-size:26px;font-weight:900;color:#38bdf8}
    .stat span{font-size:12px;color:var(--muted);font-weight:700}

    section.blk{padding:52px 0}
    .sec-head{text-align:center;margin-bottom:28px}
    .sec-tag{display:inline-block;font-size:11.5px;font-weight:800;color:#38bdf8;background:rgba(56,189,248,.12);border:1px solid rgba(56,189,248,.3);padding:4px 12px;border-radius:999px;margin-bottom:8px}
    .sec-head h2{margin:0;font-size:clamp(24px,3vw,34px);font-weight:900;color:#fff}
    .sec-head p{margin:8px auto 0;max-width:650px;color:var(--muted);font-size:14px}

    .grid-tools{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px}
    .tool-card{
      background:var(--card);border:1px solid var(--border);border-radius:18px;padding:22px;
      transition:.18s;display:flex;flex-direction:column;gap:8px;
    }
    .tool-card:hover{border-color:rgba(56,189,248,.48);transform:translateY(-3px)}
    .tool-ico{font-size:26px}
    .tool-card h3{margin:0;font-size:16px;font-weight:800;color:#fff}
    .tool-card p{margin:0;font-size:13px;color:var(--soft);line-height:1.65}

    .compare{display:grid;grid-template-columns:1fr 1fr;gap:18px}
    @media(max-width:780px){.compare{grid-template-columns:1fr}}
    .cmp-box{border-radius:20px;padding:24px;border:1px solid var(--border)}
    .cmp-bad{background:rgba(127,29,29,.18);border-color:rgba(239,68,68,.35)}
    .cmp-good{background:rgba(6,78,59,.22);border-color:rgba(16,185,129,.42)}
    .cmp-box h3{margin:0 0 12px;font-size:18px}
    .cmp-box ul{margin:0;padding-inline-start:20px;line-height:1.95;font-size:13.5px;color:var(--soft)}

    .about-card{background:var(--card);border:1px solid var(--border);border-radius:22px;padding:32px;display:grid;grid-template-columns:1.3fr 1fr;gap:26px;align-items:center}
    @media(max-width:860px){.about-card{grid-template-columns:1fr}}
    .social-row{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}

    .contact-card{background:var(--card);border:1px solid var(--border);border-radius:22px;padding:30px;max-width:760px;margin:0 auto}
    label{display:block;font-size:12px;font-weight:700;color:var(--soft);margin:12px 0 5px}
    input,textarea{
      width:100%;background:#070f21;border:1px solid var(--border);border-radius:11px;
      color:#fff;padding:11px 13px;font-family:inherit;font-size:13px;outline:none;
    }
    input:focus,textarea:focus{border-color:#38bdf8}
    .row2{display:grid;grid-template-columns:1fr 1fr;gap:12px}
    @media(max-width:600px){.row2{grid-template-columns:1fr}}
    .msg-ok{margin-top:12px;padding:10px 14px;border-radius:11px;background:rgba(16,185,129,.16);border:1px solid rgba(16,185,129,.4);color:#6ee7b7;font-size:13px;display:none}
    .msg-ok.show{display:block}

    footer{border-top:1px solid var(--border);padding:26px 22px;text-align:center;color:var(--muted);font-size:12.5px;margin-top:26px}
    .foot-links{display:flex;justify-content:center;gap:18px;flex-wrap:wrap;margin-bottom:10px;font-weight:700;color:var(--soft)}
  </style>
</head>
<body>
  <header class="nav">
    <div class="nav-inner">
      <a href="/" class="brand">
        <div class="brand-icon">H</div>
        <div>
          <div class="brand-name">HirePath AI™</div>
          <div class="brand-sub">Enterprise ATS &amp; Career Intelligence</div>
        </div>
      </a>
      <nav class="nav-links">
        <a href="#tools">الأدوات الذكية</a>
        <a href="#before-after">قبل وبعد</a>
        <a href="#about">من نحن</a>
        <a href="#contact">تواصل معنا</a>
      </nav>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <a href="/login" class="btn">تسجيل الدخول</a>
        <a href="/login?mode=register" class="btn btn-primary">ابدأ الآن مجاناً</a>
      </div>
    </div>
  </header>

  <main class="container">
    <!-- Hero -->
    <section class="hero">
      <div class="pill">● النسخة السحابية المجانية • تعمل 24/7 على شبكة Cloudflare العالمية</div>
      <h1>صناعة السير الذاتية التنفيذية بمعايير عالمية متكاملة</h1>
      <p>حوّل سيرتك الذاتية خلال ثوانٍ إلى ملف احترافي متوافق مع أنظمة الفحص الآلي ATS، مع 7 استوديوهات ذكاء اصطناعي متكاملة: فحص الوظيفة، خطابات التقديم، تحسين LinkedIn، مطابقة الوظائف، التحضير للانترفيو، وبناء موقع بورتفوليو شخصي حي.</p>
      <div class="hero-ctas">
        <a href="/login?mode=register" class="btn btn-primary btn-lg">🚀 ابدأ الآن مجاناً</a>
        <a href="#tools" class="btn btn-gold btn-lg">استكشف الـ 7 استوديوهات</a>
      </div>
      <div class="stats">
        <div class="stat"><strong>7+</strong><span>استوديوهات مهنية ذكية</span></div>
        <div class="stat"><strong>98%</strong><span>توافق قياسي مع ATS</span></div>
        <div class="stat"><strong>&lt;10s</strong><span>زمن التحليل والهندسة</span></div>
        <div class="stat"><strong>24/7</strong><span>سحابة Cloudflare العالمية</span></div>
      </div>
    </section>

    <!-- Tools -->
    <section id="tools" class="blk">
      <div class="sec-head">
        <span class="sec-tag">الاستوديو المهني الذكي</span>
        <h2>كل ما تحتاجه للحصول على وظيفة أحلامك في مكان واحد</h2>
        <p>منظومة متكاملة تبدأ من صياغة السيرة الذاتية وتنتهي بالاستعداد الكامل للمقابلة الشخصية وموقعك الشخصي الحي.</p>
      </div>
      <div class="grid-tools">
        <a href="/app" class="tool-card"><div class="tool-ico">📄</div><h3>استوديو السير الذاتية التنفيذية</h3><p>ارفع ملف PDF أو Word أو املأ استطلاعاً احترافياً، واحصل على سيرة ذاتية قياسية جاهزة للتصدير PDF وWord مجاناً.</p></a>
        <a href="/app" class="tool-card"><div class="tool-ico">🎯</div><h3>محلل التوافق مع الوظيفة (ATS)</h3><p>قارن سيرتك الذاتية بأي إعلان وظيفي واكتشف نسبة التوافق والكلمات المفتاحية الناقصة وخطة التحسين الفورية.</p></a>
        <a href="/app" class="tool-card"><div class="tool-ico">✉️</div><h3>مولّد خطابات التقديم</h3><p>خطاب تقديم مخصص للشركة والمسمى الوظيفي بنبرة تنفيذية مقنعة باللغة العربية أو الإنجليزية.</p></a>
        <a href="/app" class="tool-card"><div class="tool-ico">💼</div><h3>محسّن ملف LinkedIn الشامل</h3><p>3 عناوين SEO احترافية وقسم About جاهز للنسخ ومهارات مخصصة لرفع ظهورك أمام مسؤولي التوظيف.</p></a>
        <a href="/app" class="tool-card"><div class="tool-ico">🔍</div><h3>فرص العمل المتوافقة (AI)</h3><p>اقتراح أذكى المسميات الوظيفية المطابقة لخبراتك مع روابط بحث مباشرة على LinkedIn وWuzzuf.</p></a>
        <a href="/app" class="tool-card"><div class="tool-ico">🎤</div><h3>التجهيز للمقابلات الشخصية</h3><p>أسئلة HR وفنية مخصصة لسيرتك الذاتية مع إجابات نموذجية بطريقة STAR وعرض تعريفي 60 ثانية.</p></a>
        <a href="/app" class="tool-card"><div class="tool-ico">🌐</div><h3>استوديو البورتفوليو الشخصي الحي</h3><p>أنشئ موقعاً شخصياً متجاوباً بهوية تنفيذية على رابط عام مجاني مباشر للمشاركة في سيرتك الذاتية.</p></a>
      </div>
    </section>

    <!-- Before / After -->
    <section id="before-after" class="blk">
      <div class="sec-head">
        <span class="sec-tag">قبل وبعد</span>
        <h2>لماذا يتفوّق HirePath AI™ على السيرة الذاتية التقليدية؟</h2>
      </div>
      <div class="compare">
        <div class="cmp-box cmp-bad">
          <h3>❌ السيرة الذاتية التقليدية</h3>
          <ul>
            <li>تصميم عشوائي يُرفض آلياً داخل أنظمة ATS قبل وصوله للموظف.</li>
            <li>سرد واجبات عامة بدون أفعال قيادية أو إنجازات رقمية.</li>
            <li>نقص حاد في الكلمات المفتاحية المطلوبة في إعلان الوظيفة.</li>
            <li>لا يوجد خطاب تقديم أو بورتفوليو أو استعداد منظم للمقابلة.</li>
          </ul>
        </div>
        <div class="cmp-box cmp-good">
          <h3>✅ مع HirePath AI™</h3>
          <ul>
            <li>هيكلة فيكتورية قياسية متوافقة 100% مع أنظمة ATS العالمية.</li>
            <li>تحويل الخبرات إلى إنجازات تنفيذية واضحة ومؤثرة بدون اختلاق.</li>
            <li>تحليل فجوات فوري مع خطة تحسين لرفع نسبة المطابقة.</li>
            <li>منظومة كاملة: CV + ATS + Cover Letter + LinkedIn + Portfolio + Interview.</li>
          </ul>
        </div>
      </div>
    </section>

    <!-- About -->
    <section id="about" class="blk">
      <div class="about-card">
        <div>
          <span class="sec-tag">من نحن</span>
          <h2 style="margin:6px 0 12px;font-size:28px;font-weight:900">تطوير وملكية مصرية بمعايير عالمية</h2>
          <p style="color:var(--soft);line-height:1.8;font-size:14px;margin:0">
            تم تطوير <strong>HirePath AI™</strong> بواسطة <strong>د. م. محمود محمد محمود البرام</strong> لتمكين الكفاءات العربية والدولية من بناء حضور مهني استثنائي يجتاز أنظمة الفحص الآلي ATS ويصل إلى صناع القرار بثقة واحترافية.
          </p>
          <div class="social-row">
            <a href="https://chat.whatsapp.com/HtidfHouVGc5OdvkDKW90f" target="_blank" class="btn">💬 جروب الواتساب</a>
            <a href="https://whatsapp.com/channel/0029VbElp50Ae5VicBlcax2u" target="_blank" class="btn">📢 قناة الواتساب</a>
            <a href="https://www.linkedin.com/in/mahmoud-elbarram-1b4894105" target="_blank" class="btn">💼 LinkedIn</a>
          </div>
        </div>
        <div style="background:var(--card2);border:1px solid var(--border);border-radius:18px;padding:24px;text-align:center">
          <div style="font-size:40px;margin-bottom:8px">🏆</div>
          <h3 style="margin:0 0 6px">جاهز للمنافسة العالمية</h3>
          <p style="color:var(--muted);font-size:13px;line-height:1.65;margin:0 0 16px">سيرة ذاتية متقنة في دقائق — بدون أي خبرة تصميم وبدون أي تعقيد تقني.</p>
          <a href="/app" class="btn btn-primary" style="width:100%">دخول المنصة الآن</a>
        </div>
      </div>
    </section>

    <!-- Contact -->
    <section id="contact" class="blk">
      <div class="sec-head">
        <span class="sec-tag">تواصل معنا</span>
        <h2>هل لديك استفسار أو طلب باقة مؤسسية؟</h2>
        <p>أرسل رسالتك مباشرة وسنرد عليك في أقرب وقت — تُحفظ جميع الرسائل بأمان في قاعدة بيانات Cloudflare D1.</p>
      </div>
      <form class="contact-card" id="contact-form" onsubmit="sendContact(event)">
        <div class="row2">
          <div><label for="c-name">الاسم الكامل</label><input id="c-name" required placeholder="أدخل اسمك الكامل" /></div>
          <div><label for="c-email">البريد الإلكتروني</label><input id="c-email" type="email" required placeholder="name@example.com" /></div>
        </div>
        <label for="c-sub">الموضوع</label>
        <input id="c-sub" placeholder="استفسار عن الباقات / دعم فني / شراكة شركات" />
        <label for="c-msg">رسالتك</label>
        <textarea id="c-msg" rows="4" required placeholder="اكتب رسالتك بالتفصيل..."></textarea>
        <button type="submit" class="btn btn-primary btn-lg" id="c-btn" style="width:100%;margin-top:16px">📨 إرسال الرسالة</button>
        <div class="msg-ok" id="c-ok">✅ تم إرسال رسالتك بنجاح! شكراً لتواصلك معنا.</div>
      </form>
    </section>
  </main>

  <footer>
    <div class="foot-links">
      <a href="/">الرئيسية</a>
      <a href="/app">دخول المنصة</a>
      <a href="#tools">الأدوات الذكية</a>
      <a href="#about">من نحن</a>
      <a href="#contact">تواصل معنا</a>
    </div>
    <div>© 2026 HirePath AI™ — جميع حقوق الملكية والتطوير محفوظة لـ د. م. محمود محمد محمود البرام</div>
  </footer>

<script>
async function sendContact(e){
  e.preventDefault();
  const btn = document.getElementById('c-btn');
  const ok = document.getElementById('c-ok');
  ok.classList.remove('show');
  btn.disabled = true;
  try{
    const r = await fetch('/api/contact', {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify({
        name: document.getElementById('c-name').value.trim(),
        email: document.getElementById('c-email').value.trim(),
        subject: document.getElementById('c-sub').value.trim(),
        message: document.getElementById('c-msg').value.trim(),
      })
    });
    if(r.ok){
      ok.classList.add('show');
      document.getElementById('contact-form').reset();
    } else {
      alert('تعذر إرسال الرسالة، حاول مرة أخرى.');
    }
  } finally {
    btn.disabled = false;
  }
}
</script>
</body>
</html>`;
