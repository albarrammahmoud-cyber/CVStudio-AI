/**
 * HirePath AI™ — Enterprise Executive UI for Cloudflare Workers
 * Matches the flagship Railway design language:
 * - RTL Executive Sidebar Dock + Live Neon Postgres & Gemini status
 * - Career Readiness Progress Bar (dynamic 0%–100%)
 * - Dark Executive / Light Mode toggle + Arabic / English switch
 * - 4-Step Animated AI Generation Progress Tracker
 * - Drag-and-Drop client-side PDF/DOCX/TXT extractor (zero server cost)
 * - 5 Flagship Studios: CV Studio, ATS Analyzer, Cover Letter, LinkedIn, Live Portfolio
 * - Saved History & Outputs panel backed by Neon Postgres
 * - 2 Printable A4 Executive CV Themes + Vector PDF & Word export
 */

export const APP_HTML = `<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>HirePath AI™ — Enterprise ATS &amp; Career Intelligence Platform</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800;900&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/mammoth/1.8.0/mammoth.browser.min.js"></script>
  <style>
    :root{
      /* EXACT web/index.html Dark Enterprise Tokens */
      --bg:#0B0F19;
      --bg-glow-1:rgba(37,99,235,.16);
      --bg-glow-2:rgba(6,182,212,.12);
      --sidebar:#0f172a;
      --surface:rgba(15,23,42,.82);
      --surface-solid:#0f172a;
      --surface-2:rgba(15,23,42,.60);
      --input:#020617;
      --border:rgba(51,65,85,.55);
      --border-strong:rgba(59,130,246,.65);
      --text:#f8fafc;
      --text-soft:#cbd5e1;
      --muted:#94a3b8;
      --primary:#2563eb;
      --primary-2:#4f46e5;
      --indigo:#4f46e5;
      --ok:#10b981;
      --warn:#f59e0b;
      --danger:#ef4444;
      --shadow:0 0 50px -10px rgba(37,99,235,.22);
      --radius:18px;
      --font-ar:'Cairo','Inter',system-ui,sans-serif;
      --font-en:'Inter','Cairo',system-ui,sans-serif;
    }
    html.light{
      /* EXACT web/index.html Enterprise Light Mode Tokens */
      --bg:#f8fafc;
      --bg-glow-1:rgba(37,99,235,.06);
      --bg-glow-2:rgba(14,165,233,.05);
      --sidebar:rgba(255,255,255,.95);
      --surface:rgba(255,255,255,.94);
      --surface-solid:#ffffff;
      --surface-2:#f8fafc;
      --input:#ffffff;
      --border:#e2e8f0;
      --border-strong:rgba(37,99,235,.48);
      --text:#0f172a;
      --text-soft:#334155;
      --muted:#64748b;
      --shadow:0 10px 30px -12px rgba(15,23,42,.08);
    }
    html.creative{
      /* EXACT web/index.html Creative Mode Tokens */
      --bg:#0d061f;
      --bg-glow-1:rgba(192,38,211,.22);
      --bg-glow-2:rgba(6,182,212,.20);
      --sidebar:#130829;
      --surface:linear-gradient(160deg,rgba(31,16,62,.86),rgba(16,22,48,.86));
      --surface-solid:#130829;
      --surface-2:rgba(20,10,44,.90);
      --input:#130829;
      --border:rgba(192,132,252,.26);
      --border-strong:rgba(34,211,238,.55);
      --primary:#c026d3;
      --primary-2:#0891b2;
      --shadow:0 0 55px -12px rgba(192,38,211,.28);
    }
    html.creative body{
      background:
        radial-gradient(circle at 15% 15%,rgba(192,38,211,.22),transparent 40%),
        radial-gradient(circle at 85% 20%,rgba(6,182,212,.20),transparent 42%),
        radial-gradient(circle at 50% 90%,rgba(245,158,11,.12),transparent 45%),
        linear-gradient(145deg,#0d061f 0%,#190a35 52%,#0a192f 100%) !important;
    }
    html.creative .hero h1{background:linear-gradient(135deg,#f472b6 0%,#c084fc 48%,#22d3ee 100%);-webkit-background-clip:text;background-clip:text}
    html.creative .btn-primary{background:linear-gradient(135deg,#c026d3,#7c3aed,#0891b2)}
    .theme-pills{display:inline-flex;background:var(--surface-2);border:1px solid var(--border);border-radius:11px;padding:3px;gap:2px}
    .theme-pills button{border:none;background:transparent;color:var(--muted);padding:5px 9px;border-radius:8px;font-family:inherit;font-size:11.5px;font-weight:700;cursor:pointer;transition:.15s}
    .theme-pills button.active{background:linear-gradient(135deg,#2563eb,#06b6d4);color:#fff}
    html.creative .theme-pills button.active{background:linear-gradient(135deg,#c026d3,#0891b2)}
    .btn-gold{background:linear-gradient(135deg,rgba(245,158,11,.22),rgba(217,119,6,.12));border-color:rgba(245,158,11,.5);color:#fcd34d}
    html.light .btn-gold{color:#b45309}
    .btn-role{background:linear-gradient(135deg,rgba(79,70,229,.28),rgba(37,99,235,.22));border-color:rgba(99,102,241,.5);color:#c7d2fe}
    html.light .btn-role{color:#3730a3}
    .copyright-chip{font-size:10px;color:var(--muted);line-height:1.35;max-width:240px;font-weight:600;text-align:start}
    /* Two Big Entry Mode Cards (exact Railway order & slate-900/blue-600 styling) */
    .entry-cards{display:grid;grid-template-columns:1fr 1fr;gap:14px}
    @media(max-width:760px){.entry-cards{grid-template-columns:1fr}}
    .entry-card{
      border:1px solid rgba(51,65,85,.55);border-radius:16px;padding:18px 20px;cursor:pointer;
      background:rgba(15,23,42,.80);color:var(--text);text-align:start;font-family:inherit;
      display:flex;align-items:center;gap:14px;transition:all .18s ease;
    }
    html.light .entry-card{background:#fff;border-color:#e2e8f0}
    .entry-card:hover{border-color:rgba(59,130,246,.55);transform:translateY(-1px)}
    .entry-card.active{
      background:linear-gradient(90deg,#2563eb 0%,#4f46e5 100%);
      border-color:rgba(96,165,250,.55);color:#fff;box-shadow:0 12px 28px rgba(37,99,235,.32);
    }
    .entry-card strong{display:block;font-size:15px;font-weight:800}
    .entry-card small{display:block;font-size:11.5px;opacity:.86;margin-top:3px}
    .entry-ico{width:42px;height:42px;border-radius:12px;flex-shrink:0;display:flex;align-items:center;justify-content:center;background:rgba(255,255,255,.14)}
    .nav-pill.new{background:rgba(245,158,11,.2);color:#fbbf24}
    .nav-pill.prep{background:rgba(217,70,239,.2);color:#e879f9}
    .plan-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin-top:10px}
    .plan-card{background:var(--surface-2);border:1px solid var(--border);border-radius:15px;padding:16px;display:flex;flex-direction:column;gap:8px}
    .plan-card.popular{border-color:#f59e0b;box-shadow:0 0 0 1px rgba(245,158,11,.35)}
    .plan-price{font-family:var(--font-en);font-size:24px;font-weight:900;color:#38bdf8}
    .job-card{background:var(--surface-2);border:1px solid var(--border);border-radius:14px;padding:15px;margin-bottom:11px}
    .job-head{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
    .qa-card{background:var(--surface-2);border:1px solid var(--border);border-radius:13px;padding:14px;margin-bottom:10px}
    .qa-card summary{cursor:pointer;font-weight:800;font-size:13.5px;color:var(--text)}
    *{box-sizing:border-box}
    html,body{margin:0;padding:0}
    body{
      font-family:var(--font-ar);
      color:var(--text);
      min-height:100vh;
      background:
        radial-gradient(circle at 12% 8%, var(--bg-glow-1), transparent 36%),
        radial-gradient(circle at 88% 12%, var(--bg-glow-2), transparent 34%),
        var(--bg);
      overflow-x:hidden;
    }
    html[dir="ltr"] body{font-family:var(--font-en)}

    /* Custom Scrollbar */
    ::-webkit-scrollbar{width:7px;height:7px}
    ::-webkit-scrollbar-track{background:transparent}
    ::-webkit-scrollbar-thumb{background:#334155;border-radius:99px}
    html.light ::-webkit-scrollbar-thumb{background:#cbd5e1}

    /* Shell Layout */
    .app-shell{display:grid;grid-template-columns:258px 1fr;min-height:100vh}
    @media(max-width:1060px){
      .app-shell{grid-template-columns:1fr}
      .sidebar{position:fixed;inset-block:0;inset-inline-start:0;width:270px;z-index:60;transform:translateX(105%);transition:transform .24s ease;box-shadow:var(--shadow)}
      html[dir="ltr"] .sidebar{transform:translateX(-105%)}
      .sidebar.open{transform:translateX(0)!important}
      .mobile-backdrop.show{display:block!important}
      .mobile-menu-btn{display:inline-flex!important}
    }
    .mobile-backdrop{display:none;position:fixed;inset:0;background:rgba(2,6,23,.68);z-index:55;backdrop-filter:blur(3px)}
    .mobile-menu-btn{display:none!important}

    /* Sidebar Dock */
    .sidebar{
      background:var(--sidebar);
      border-inline-end:1px solid var(--border);
      padding:20px 16px;
      display:flex;
      flex-direction:column;
      gap:18px;
      position:sticky;
      top:0;
      height:100vh;
      overflow-y:auto;
    }
    .brand-row{display:flex;align-items:center;gap:12px;padding:4px 4px 14px;border-bottom:1px solid var(--border)}
    .brand-icon{
      width:42px;height:42px;border-radius:13px;flex-shrink:0;
      background:linear-gradient(135deg,#2563eb 0%,#4f46e5 52%,#06b6d4 100%);
      display:flex;align-items:center;justify-content:center;
      color:#fff;font-weight:900;font-size:18px;
      box-shadow:0 10px 26px rgba(37,99,235,.35);
    }
    .brand-title{font-family:var(--font-en);font-weight:800;font-size:17px;letter-spacing:-.2px;color:var(--text);line-height:1.1}
    .brand-sub{font-size:10.5px;color:var(--muted);margin-top:2px;font-weight:600}
    .nav-section-lbl{font-size:11px;font-weight:800;color:var(--muted);padding:0 6px;letter-spacing:.3px}
    .nav-list{display:flex;flex-direction:column;gap:6px}
    .nav-item{
      width:100%;border:1px solid transparent;background:transparent;color:var(--text-soft);
      border-radius:13px;padding:10px 12px;cursor:pointer;
      display:flex;align-items:center;justify-content:space-between;gap:10px;
      font-family:inherit;font-size:13px;font-weight:700;text-align:start;
      transition:all .16s ease;
    }
    .nav-item:hover{background:rgba(56,189,248,.07);border-color:var(--border);color:var(--text)}
    .nav-item.active{
      background:linear-gradient(135deg,rgba(37,99,235,.22),rgba(6,182,212,.14));
      border-color:rgba(56,189,248,.48);color:#fff;
      box-shadow:0 8px 20px rgba(37,99,235,.15);
    }
    html.light .nav-item.active{color:#1d4ed8;background:linear-gradient(135deg,rgba(37,99,235,.11),rgba(6,182,212,.09))}
    .nav-left{display:flex;align-items:center;gap:10px;min-width:0}
    .nav-ico{
      width:28px;height:28px;border-radius:8px;flex-shrink:0;
      display:flex;align-items:center;justify-content:center;
      background:rgba(148,163,184,.12);color:#93c5fd;
    }
    .nav-item.active .nav-ico{background:linear-gradient(135deg,#2563eb,#06b6d4);color:#fff}
    .nav-pill{
      font-family:var(--font-en);font-size:9.5px;font-weight:800;
      padding:2px 6px;border-radius:6px;letter-spacing:.4px;
      background:rgba(148,163,184,.12);color:var(--muted);flex-shrink:0;
    }
    .nav-pill.ai{background:rgba(59,130,246,.16);color:#60a5fa}
    .nav-pill.ats{background:rgba(168,85,247,.16);color:#c084fc}
    .nav-pill.pdf{background:rgba(16,185,129,.16);color:#34d399}
    .nav-pill.seo{background:rgba(14,165,233,.16);color:#38bdf8}
    .nav-pill.web{background:rgba(245,158,11,.16);color:#fbbf24}

    .sidebar-footer{margin-top:auto;display:flex;flex-direction:column;gap:10px}
    .status-card{
      background:var(--surface-2);border:1px solid var(--border);border-radius:14px;
      padding:12px;font-size:11.5px;display:flex;flex-direction:column;gap:7px;
    }
    .st-row{display:flex;align-items:center;justify-content:space-between;gap:8px}
    .dot{width:8px;height:8px;border-radius:50%;background:var(--ok);display:inline-block;box-shadow:0 0 10px rgba(16,185,129,.7)}
    .dot.warn{background:var(--warn);box-shadow:0 0 10px rgba(245,158,11,.7)}
    .role-chip{
      display:inline-flex;align-items:center;justify-content:center;
      background:rgba(37,99,235,.14);border:1px solid rgba(59,130,246,.32);
      color:#93c5fd;border-radius:9px;padding:4px 9px;font-size:10.5px;font-weight:700;
    }
    html.light .role-chip{color:#1d4ed8}
    .copy-note{font-size:10px;color:var(--muted);text-align:center;line-height:1.45;padding:0 4px}

    /* Main Column */
    .main{display:flex;flex-direction:column;min-width:0}
    .topbar{
      position:sticky;top:0;z-index:30;
      background:rgba(15,23,42,.92);backdrop-filter:blur(14px);
      border-bottom:1px solid #1e293b;
      padding:10px 18px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;
    }
    html.light .topbar{background:rgba(255,255,255,.95);border-bottom-color:#e2e8f0}
    html.creative .topbar{background:rgba(20,10,44,.90);border-bottom-color:rgba(192,132,252,.22)}
    .topbar-group{display:flex;align-items:center;gap:8px;flex-wrap:wrap}

    .btn{
      border:1px solid var(--border);background:var(--surface-2);color:var(--text);
      padding:8px 14px;border-radius:11px;font-family:inherit;font-size:12.5px;font-weight:700;
      cursor:pointer;transition:all .16s ease;display:inline-flex;align-items:center;justify-content:center;gap:7px;
      text-decoration:none;white-space:nowrap;
    }
    .btn:hover{border-color:var(--border-strong);transform:translateY(-1px)}
    .btn:active{transform:translateY(0)}
    .btn:disabled{opacity:.5;cursor:not-allowed;transform:none}
    .btn-primary{
      background:linear-gradient(90deg,#2563eb 0%,#4f46e5 100%);
      border-color:transparent;color:#fff;
      box-shadow:0 10px 26px rgba(37,99,235,.28);
    }
    .btn-primary:hover{filter:brightness(1.08)}
    .btn-ok{background:linear-gradient(135deg,#059669,#10b981);border-color:transparent;color:#fff}
    .btn-danger{background:rgba(239,68,68,.12);border-color:rgba(239,68,68,.35);color:#fca5a5}
    html.light .btn-danger{color:#b91c1c}
    .btn-sm{padding:6px 11px;font-size:11.5px;border-radius:9px}

    .content{max-width:1280px;width:100%;margin:0 auto;padding:20px 22px 44px;display:flex;flex-direction:column;gap:18px}

    /* Readiness Meter Card */
    .readiness-card{
      background:linear-gradient(135deg,rgba(16,185,129,.10),rgba(15,23,42,.86) 55%);
      border:1px solid rgba(16,185,129,.28);border-radius:var(--radius);
      padding:14px 18px;display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;
    }
    html.light .readiness-card{background:linear-gradient(135deg,rgba(16,185,129,.10),#fff 60%)}
    .readiness-info{display:flex;align-items:center;gap:14px;flex:1;min-width:240px}
    .readiness-pct{
      font-family:var(--font-en);font-weight:800;font-size:20px;color:#34d399;
      background:rgba(16,185,129,.14);border:1px solid rgba(16,185,129,.35);
      border-radius:12px;padding:6px 13px;min-width:74px;text-align:center;
    }
    .readiness-track{height:8px;background:rgba(148,163,184,.18);border-radius:99px;overflow:hidden;margin-top:6px;width:100%;max-width:340px}
    .readiness-fill{height:100%;background:linear-gradient(90deg,#10b981,#06b6d4);width:0%;transition:width .4s ease}
    .readiness-steps{display:flex;flex-wrap:wrap;gap:6px}
    .r-step{
      font-size:11px;font-weight:700;padding:4px 10px;border-radius:999px;
      background:rgba(148,163,184,.10);border:1px solid var(--border);color:var(--muted);
    }
    .r-step.done{background:rgba(16,185,129,.16);border-color:rgba(16,185,129,.42);color:#6ee7b7}
    html.light .r-step.done{color:#047857}

    /* Hero Banner */
    .hero{text-align:center;padding:8px 8px 4px}
    .hero-badge{
      display:inline-flex;align-items:center;gap:8px;
      padding:5px 14px;border-radius:999px;font-size:11.5px;font-weight:700;
      background:rgba(56,189,248,.10);border:1px solid rgba(56,189,248,.30);color:#7dd3fc;margin-bottom:10px;
    }
    html.light .hero-badge{color:#0369a1;background:rgba(14,165,233,.10)}
    .hero h1{
      margin:0;font-size:clamp(24px,3.2vw,36px);font-weight:900;line-height:1.25;
      background:linear-gradient(135deg,#fff 10%,#93c5fd 55%,#38bdf8 100%);
      -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
    }
    html.light .hero h1{background:linear-gradient(135deg,#1d4ed8 0%,#4338ca 55%,#0284c7 100%);-webkit-background-clip:text;background-clip:text}
    .hero p{margin:8px auto 0;max-width:690px;color:var(--muted);font-size:13.5px;line-height:1.65}

    /* Workspace Grid */
    .workspace{display:grid;grid-template-columns:420px 1fr;gap:18px;align-items:start}
    @media(max-width:1200px){.workspace{grid-template-columns:1fr}}

    .card{
      background:var(--surface);backdrop-filter:blur(10px);
      border:1px solid var(--border);border-radius:var(--radius);
      padding:20px;box-shadow:var(--shadow);
    }
    .card-head{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:14px;padding-bottom:12px;border-bottom:1px solid var(--border)}
    .card-title{margin:0;font-size:15px;font-weight:800;display:flex;align-items:center;gap:8px;color:var(--text)}
    .tag{font-size:10.5px;font-weight:700;padding:3px 9px;border-radius:999px;background:rgba(16,185,129,.14);color:#6ee7b7;border:1px solid rgba(16,185,129,.3)}
    html.light .tag{color:#047857}

    /* Inputs & Dropzone */
    .dropzone{
      border:2px dashed rgba(56,189,248,.35);border-radius:15px;padding:20px 14px;
      text-align:center;background:rgba(37,99,235,.06);cursor:pointer;
      transition:all .18s ease;margin-bottom:10px;display:block;
    }
    .dropzone:hover,.dropzone.drag{border-color:#38bdf8;background:rgba(37,99,235,.13);transform:translateY(-1px)}
    .drop-icon{
      width:44px;height:44px;margin:0 auto 8px;border-radius:12px;
      background:rgba(56,189,248,.14);color:#38bdf8;
      display:flex;align-items:center;justify-content:center;
    }
    .dropzone strong{display:block;font-size:13px;color:var(--text)}
    .dropzone small{display:block;color:var(--muted);font-size:11px;margin-top:3px}

    label.fl{display:flex;align-items:center;justify-content:space-between;font-size:12px;font-weight:700;color:var(--text-soft);margin:12px 0 5px}
    .char-cnt{font-family:var(--font-en);font-size:10.5px;color:var(--muted);font-weight:600}
    input,select,textarea{
      width:100%;background:var(--input);border:1px solid var(--border);
      border-radius:11px;color:var(--text);padding:10px 12px;
      font-family:inherit;font-size:13px;outline:none;transition:border-color .15s,box-shadow .15s;
    }
    input:focus,select:focus,textarea:focus{border-color:#38bdf8;box-shadow:0 0 0 3px rgba(56,189,248,.14)}
    textarea{min-height:135px;resize:vertical;line-height:1.6}
    .grid2{display:grid;grid-template-columns:1fr 1fr;gap:10px}
    .extra-field{display:none}

    /* 4-Step Animated Progress Tracker */
    .stepper{display:none;margin-top:14px;background:var(--surface-2);border:1px solid var(--border);border-radius:14px;padding:12px;gap:8px;flex-direction:column}
    .stepper.show{display:flex}
    .step-row{display:flex;align-items:center;justify-content:space-between;font-size:12px;padding:7px 10px;border-radius:9px;background:rgba(148,163,184,.06);color:var(--muted);border:1px solid transparent}
    .step-row.active{color:#fff;border-color:rgba(56,189,248,.45);background:rgba(37,99,235,.16)}
    html.light .step-row.active{color:#1d4ed8}
    .step-row.done{color:#34d399;border-color:rgba(16,185,129,.35);background:rgba(16,185,129,.09)}
    .spin{width:14px;height:14px;border:2px solid rgba(255,255,255,.25);border-top-color:#38bdf8;border-radius:50%;animation:sp .8s linear infinite;display:inline-block}
    @keyframes sp{to{transform:rotate(360deg)}}

    .alert{margin-top:12px;padding:10px 12px;border-radius:11px;font-size:12px;display:none;line-height:1.5;border:1px solid var(--border);background:var(--surface-2)}
    .alert.show{display:block}
    .alert.ok{border-color:rgba(16,185,129,.4);background:rgba(16,185,129,.12);color:#6ee7b7}
    html.light .alert.ok{color:#047857}
    .alert.err{border-color:rgba(239,68,68,.4);background:rgba(239,68,68,.12);color:#fecaca}
    html.light .alert.err{color:#b91c1c}

    /* Output Panes */
    .pane{display:none}.pane.active{display:block}
    .toolbar{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:14px}
    .pill-score{
      display:inline-flex;align-items:center;gap:6px;padding:4px 12px;border-radius:999px;
      background:rgba(16,185,129,.14);border:1px solid rgba(16,185,129,.4);color:#34d399;
      font-family:var(--font-en);font-weight:800;font-size:12.5px;
    }

    /* Printable A4 Executive Sheet */
    #cv-sheet{
      background:#ffffff;color:#0f172a;border-radius:12px;padding:34px 38px;min-height:620px;
      box-shadow:0 20px 60px rgba(0,0,0,.35);line-height:1.52;font-size:12.4px;
      border:1px solid rgba(15,23,42,.08);
    }
    #cv-sheet .empty-state{text-align:center;padding:120px 24px;color:#64748b}
    #cv-sheet .empty-badge{width:62px;height:62px;margin:0 auto 14px;border-radius:18px;background:#eff6ff;color:#2563eb;display:flex;align-items:center;justify-content:center}
    #cv-sheet .cv-hero{text-align:center;border-bottom:2.5px solid #0f2942;padding-bottom:10px;margin-bottom:14px}
    #cv-sheet h1{margin:0;font-size:23px;font-weight:900;color:#0f172a;letter-spacing:-.2px}
    #cv-sheet .headline{font-weight:800;font-size:12.8px;color:#1e40af;margin:3px 0 6px}
    #cv-sheet .contact{font-size:10.8px;color:#475569;border:none;padding:0;margin:0;display:block;text-align:center}
    #cv-sheet .sec{margin-bottom:12px;page-break-inside:avoid;break-inside:avoid}
    #cv-sheet .sec-title{font-size:12px;font-weight:900;color:#0f2942;border-bottom:1.2px solid #cbd5e1;padding-bottom:3px;margin:0 0 7px;letter-spacing:.2px}
    #cv-sheet .skills{display:grid;grid-template-columns:1fr 1fr;gap:4px 18px}
    #cv-sheet .skill{background:none;color:#334155;border:none;border-radius:0;padding:1px 0;font-size:11.1px;font-weight:600;display:flex;align-items:flex-start;gap:6px}
    #cv-sheet .skill::before{content:'▪';color:#2563eb;font-size:10px;line-height:1.45;flex-shrink:0}
    #cv-sheet .exp{margin-bottom:9px}
    #cv-sheet .exp-head{display:flex;justify-content:space-between;align-items:baseline;gap:10px;font-weight:800;color:#0f172a;font-size:12px}
    #cv-sheet .exp-date{color:#1e40af;font-size:10.8px;font-weight:700;white-space:nowrap}
    #cv-sheet .exp-sub{color:#475569;font-size:11px;font-weight:600;margin:1px 0 3px;display:flex;justify-content:space-between;gap:10px}
    #cv-sheet ul{margin:3px 0 0;padding-inline-start:0;list-style:none}
    #cv-sheet li{margin:2px 0;color:#334155;font-size:11.2px;position:relative;padding-inline-start:12px;text-align:justify}
    #cv-sheet li::before{content:'▪';color:#2563eb;position:absolute;inset-inline-start:0;top:0;font-size:9.5px}
    /* Modern Executive Theme Variant */
    #cv-sheet.theme-modern .cv-hero{background:#0f2942;color:#fff;margin:-34px -38px 16px;padding:24px 38px 18px;border-radius:12px 12px 0 0;border-bottom:none}
    #cv-sheet.theme-modern .cv-hero h1{color:#fff}
    #cv-sheet.theme-modern .cv-hero .headline{color:#7dd3fc}
    #cv-sheet.theme-modern .cv-hero .contact{color:#cbd5e1}
    #cv-sheet.theme-modern .sec-title{color:#0f2942;border-bottom:2px solid #0ea5e9}

    /* Studio Sub-boxes */
    .subbox{background:var(--surface-2);border:1px solid var(--border);border-radius:14px;padding:15px;margin-bottom:12px}
    .subbox h4{margin:0 0 9px;font-size:13px;color:#38bdf8;font-weight:800}
    html.light .subbox h4{color:#1d4ed8}
    .chip{display:inline-flex;align-items:center;padding:4px 10px;border-radius:999px;font-size:11.5px;font-weight:700;margin:3px}
    .chip-ok{background:rgba(16,185,129,.14);color:#6ee7b7;border:1px solid rgba(16,185,129,.35)}
    .chip-miss{background:rgba(239,68,68,.13);color:#fca5a5;border:1px solid rgba(239,68,68,.35)}
    .chip-blue{background:rgba(56,189,248,.13);color:#7dd3fc;border:1px solid rgba(56,189,248,.3)}
    html.light .chip-ok{color:#047857} html.light .chip-miss{color:#b91c1c} html.light .chip-blue{color:#0369a1}
    .bar-track{height:8px;background:rgba(148,163,184,.2);border-radius:99px;overflow:hidden;margin-top:4px}
    .bar-fill{height:100%;background:linear-gradient(90deg,#2563eb,#10b981);border-radius:99px}

    /* History Table */
    .history-grid{display:grid;gap:9px}
    .h-row{
      display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;
      background:var(--surface-2);border:1px solid var(--border);border-radius:13px;padding:12px 14px;
    }

    /* Modal */
    .modal-bg{position:fixed;inset:0;background:rgba(2,6,23,.76);backdrop-filter:blur(5px);display:none;align-items:center;justify-content:center;z-index:80;padding:16px}
    .modal-bg.show{display:flex}
    .modal{width:100%;max-width:420px;background:var(--surface-solid);border:1px solid var(--border);border-radius:20px;padding:24px;box-shadow:var(--shadow)}
    .auth-tabs{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:14px;background:var(--input);padding:4px;border-radius:11px;border:1px solid var(--border)}
    .auth-tabs button{border:none;background:transparent;color:var(--muted);padding:8px;border-radius:8px;font-family:inherit;font-weight:700;cursor:pointer}
    .auth-tabs button.active{background:linear-gradient(135deg,#2563eb,#0ea5e9);color:#fff}

    /* Executive Admin CRM / RBAC / Inbox Styles */
    .admin-hero{
      background:linear-gradient(135deg,rgba(37,99,235,.16),rgba(15,23,42,.92) 60%);
      border:1px solid rgba(56,189,248,.28);border-radius:16px;padding:18px 20px;
      display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;margin-bottom:16px;
    }
    html.light .admin-hero{background:linear-gradient(135deg,rgba(37,99,235,.08),#fff 65%)}
    .admin-hero h3{margin:0;font-size:17px;font-weight:900;display:flex;align-items:center;gap:8px}
    .admin-hero p{margin:4px 0 0;font-size:12px;color:var(--muted)}
    .kpi-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-bottom:16px}
    .kpi-card{
      background:var(--surface-2);border:1px solid var(--border);border-radius:15px;padding:15px 16px;
      position:relative;overflow:hidden;transition:.16s;
    }
    .kpi-card:hover{border-color:rgba(56,189,248,.4);transform:translateY(-1px)}
    .kpi-card::before{content:'';position:absolute;top:0;inset-inline:0;height:3px;background:var(--kpi-color,#38bdf8)}
    .kpi-val{font-family:var(--font-en);font-size:26px;font-weight:900;line-height:1.1;color:var(--text)}
    .kpi-lbl{font-size:11.5px;color:var(--muted);font-weight:700;margin-top:4px}
    .sub-grid{display:grid;gap:12px}
    .sub-card{
      background:var(--surface-2);border:1px solid var(--border);border-radius:16px;padding:16px 18px;
      display:flex;flex-direction:column;gap:12px;transition:.16s;
    }
    .sub-card:hover{border-color:rgba(56,189,248,.42)}
    .sub-top{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
    .sub-ident{display:flex;align-items:center;gap:12px}
    .sub-avatar{
      width:44px;height:44px;border-radius:13px;flex-shrink:0;font-family:var(--font-en);
      font-weight:900;font-size:17px;color:#fff;display:flex;align-items:center;justify-content:center;
      background:linear-gradient(135deg,#0d9488,#0284c7);box-shadow:0 8px 20px rgba(2,132,199,.25);
    }
    .sub-avatar.admin{background:linear-gradient(135deg,#4f46e5,#2563eb)}
    .sub-avatar.pro{background:linear-gradient(135deg,#059669,#10b981)}
    .sub-badges{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
    .pill-role{padding:3px 10px;border-radius:999px;font-size:10.5px;font-weight:800;font-family:var(--font-en);text-transform:uppercase}
    .pr-admin{background:rgba(99,102,241,.2);color:#a5b4fc;border:1px solid rgba(99,102,241,.45)}
    .pr-pro{background:rgba(16,185,129,.18);color:#6ee7b7;border:1px solid rgba(16,185,129,.42)}
    .pr-basic{background:rgba(148,163,184,.16);color:#cbd5e1;border:1px solid rgba(148,163,184,.3)}
    html.light .pr-basic{color:#334155}
    .sub-controls{
      display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;
      padding-top:10px;border-top:1px solid var(--border);
    }
    .quota-strip{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
    .q-pill{
      font-family:var(--font-en);font-size:11px;font-weight:700;padding:3px 8px;border-radius:7px;
      background:var(--input);border:1px solid var(--border);color:var(--text-soft);
    }
    .grant-bar{
      display:flex;align-items:center;gap:6px;flex-wrap:wrap;
      background:rgba(245,158,11,.06);border:1px solid rgba(245,158,11,.24);border-radius:12px;padding:8px 10px;
    }
    .rbac-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px}
    .rbac-card{background:var(--surface-2);border:1px solid var(--border);border-radius:16px;padding:18px;display:flex;flex-direction:column;gap:12px}
    .perm-row{
      display:flex;align-items:center;justify-content:space-between;gap:10px;
      background:var(--input);border:1px solid var(--border);border-radius:10px;padding:9px 12px;
      font-size:12.5px;cursor:pointer;transition:.14s;
    }
    .perm-row:hover{border-color:rgba(56,189,248,.4)}
    .msg-card{
      background:var(--surface-2);border:1px solid var(--border);border-inline-start:3px solid #38bdf8;
      border-radius:14px;padding:16px 18px;display:flex;flex-direction:column;gap:6px;
    }

    /* Pixel-matched Pricing Modal (Micro-transactions + Bundles Cards) */
    .pricing-modal{
      width:100%;max-width:980px;max-height:92vh;overflow-y:auto;
      background:#080e1c;border:1px solid #1e293b;border-radius:22px;padding:24px 26px;
      box-shadow:0 30px 90px rgba(0,0,0,.65);
    }
    html.light .pricing-modal{background:#f8fafc;border-color:#cbd5e1}
    .pricing-back{
      display:inline-flex;align-items:center;gap:6px;padding:7px 14px;border-radius:999px;
      background:rgba(245,158,11,.10);border:1px solid rgba(245,158,11,.35);color:#fcd34d;
      font-family:inherit;font-size:12px;font-weight:700;cursor:pointer;
    }
    html.light .pricing-back{color:#b45309}
    .pricing-pill{
      display:inline-flex;align-items:center;gap:6px;padding:4px 14px;border-radius:999px;
      background:rgba(245,158,11,.12);border:1px solid rgba(245,158,11,.38);color:#fcd34d;
      font-size:11.5px;font-weight:800;margin-bottom:10px;
    }
    .pricing-promo{
      display:inline-flex;align-items:center;gap:10px;flex-wrap:wrap;justify-content:center;
      padding:8px 16px;border-radius:999px;margin:12px auto 14px;
      background:rgba(245,158,11,.10);border:1px solid rgba(245,158,11,.42);
      color:#fde68a;font-size:12px;font-weight:700;
    }
    .promo-chip{
      background:linear-gradient(90deg,#f59e0b,#10b981);color:#04131c;
      font-weight:900;font-size:10.5px;padding:3px 9px;border-radius:999px;
    }
    .micro-banner{
      display:inline-flex;align-items:center;gap:8px;padding:9px 22px;border-radius:999px;
      background:linear-gradient(90deg,#ea580c,#f59e0b);color:#fff;
      font-weight:900;font-size:13px;box-shadow:0 8px 24px rgba(245,158,11,.32);margin:6px 0 20px;
    }
    .pay-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
    @media(max-width:860px){.pay-grid{grid-template-columns:1fr 1fr}}
    @media(max-width:560px){.pay-grid{grid-template-columns:1fr}}
    .pay-card{
      background:#0d1527;border:1px solid rgba(51,65,85,.55);border-radius:18px;padding:20px;
      display:flex;flex-direction:column;gap:10px;transition:.16s;text-align:start;
    }
    html.light .pay-card{background:#fff;border-color:#e2e8f0}
    .pay-card:hover{border-color:rgba(245,158,11,.5);transform:translateY(-2px)}
    .pay-ico{
      width:40px;height:40px;border-radius:11px;display:flex;align-items:center;justify-content:center;
      font-size:18px;border:1px solid rgba(255,255,255,.12);
    }
    .pay-card h4{margin:2px 0 0;font-size:15px;font-weight:800;color:var(--text);line-height:1.4}
    .pay-card p{margin:0;font-size:12px;color:var(--muted);line-height:1.6;flex:1}
    .pay-price-row{
      display:flex;align-items:baseline;gap:8px;flex-wrap:wrap;
      padding-top:10px;border-top:1px solid rgba(51,65,85,.45);
    }
    .pay-num{font-family:var(--font-en);font-size:24px;font-weight:900}
    .pay-old{color:#f87171;text-decoration:line-through;font-size:12px;font-weight:700}
    .pay-off{
      background:rgba(16,185,129,.18);border:1px solid rgba(16,185,129,.42);color:#34d399;
      font-family:var(--font-en);font-size:10px;font-weight:800;padding:2px 7px;border-radius:999px;
    }
    .pay-btn{
      width:100%;padding:10px;border-radius:11px;font-family:inherit;font-size:13px;font-weight:800;
      cursor:pointer;border:1px solid rgba(99,102,241,.4);background:rgba(79,70,229,.22);color:#e0e7ff;
      transition:.15s;
    }
    .pay-btn:hover{filter:brightness(1.12)}
    .pay-btn.amber{background:rgba(245,158,11,.18);border-color:rgba(245,158,11,.5);color:#fde68a}
    html.light .pay-btn{color:#312e81} html.light .pay-btn.amber{color:#92400e}

    /* Crisp scrollbar-free single-row topbar */
    .topbar{scrollbar-width:none;-ms-overflow-style:none}
    .topbar::-webkit-scrollbar{display:none}
    .studio-empty{
      text-align:center;padding:64px 24px;border-radius:16px;
      background:var(--surface-2);border:1px dashed var(--border);color:var(--muted);
    }
    .studio-empty-ico{
      width:58px;height:58px;margin:0 auto 14px;border-radius:17px;
      background:linear-gradient(135deg,rgba(37,99,235,.18),rgba(6,182,212,.14));
      border:1px solid rgba(56,189,248,.32);color:#38bdf8;font-size:26px;
      display:flex;align-items:center;justify-content:center;
    }
    .studio-empty h4{margin:0 0 6px;color:var(--text);font-size:16px;font-weight:800}
    .studio-empty p{margin:0 auto;max-width:420px;font-size:12.8px;line-height:1.65;color:var(--muted)}
    .app-footer{
      margin-top:8px;padding:14px 18px;border-top:1px solid var(--border);
      display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;
      font-size:11.5px;color:var(--muted);
    }
    .app-footer a{color:var(--text-soft);text-decoration:none;font-weight:700}
    .app-footer a:hover{color:#38bdf8}

    /* 100% Pixel-matched CRM Table & Subscriber Detail Modal */
    .crm-alert-box{
      border-radius:16px;padding:16px 18px;margin-bottom:14px;
      background:rgba(15,23,42,.72);border:1px solid rgba(245,158,11,.35);
    }
    .crm-alert-box.cyan{border-color:rgba(56,189,248,.32)}
    .crm-alert-head{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:10px}
    .crm-tbl-wrap{background:rgba(15,23,42,.78);border:1px solid rgba(51,65,85,.55);border-radius:16px;overflow-x:auto}
    .crm-row{
      display:grid;grid-template-columns:minmax(220px,1.5fr) 140px 86px 92px 100px 110px 132px;
      align-items:center;gap:10px;padding:13px 16px;border-bottom:1px solid rgba(51,65,85,.42);
      transition:.14s;min-width:860px;
    }
    .crm-row:last-child{border-bottom:none}
    .crm-row:hover{background:rgba(30,41,59,.45)}
    .crm-detail-btn{
      border:1px solid rgba(16,185,129,.45);background:rgba(16,185,129,.12);color:#34d399;
      border-radius:10px;padding:7px 10px;font-family:inherit;font-size:11.5px;font-weight:800;
      cursor:pointer;line-height:1.25;text-align:center;transition:.15s;
    }
    .crm-detail-btn:hover{background:rgba(16,185,129,.22)}
    .detail-modal{
      width:100%;max-width:980px;max-height:92vh;overflow-y:auto;
      background:#0B0F19;border:1px solid #1e293b;border-radius:22px;padding:24px 26px;
      box-shadow:0 30px 90px rgba(0,0,0,.72);
    }
    html.light .detail-modal{background:#f8fafc;border-color:#cbd5e1}
    .dt-grid2{display:grid;grid-template-columns:1fr 1.25fr;gap:14px;margin-top:14px}
    @media(max-width:840px){.dt-grid2{grid-template-columns:1fr}}
    .dt-card{background:rgba(15,23,42,.82);border:1px solid rgba(51,65,85,.55);border-radius:16px;padding:18px}
    html.light .dt-card{background:#fff;border-color:#e2e8f0}
    .dt-card h4{margin:0 0 12px;font-size:13.5px;font-weight:800;display:flex;align-items:center;justify-content:space-between;gap:8px}
    .stat-3{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:12px}
    .stat-tile{background:#020617;border:1px solid rgba(51,65,85,.55);border-radius:12px;padding:12px 8px;text-align:center}
    html.light .stat-tile{background:#f8fafc;border-color:#e2e8f0}
    .stat-tile strong{display:block;font-family:var(--font-en);font-size:20px;font-weight:900}
    .stat-tile small{font-size:11px;color:var(--muted)}
    .grant-panel{
      margin-top:14px;border-radius:16px;padding:16px 18px;
      background:rgba(245,158,11,.05);border:1px solid rgba(245,158,11,.35);
    }
    .grant-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(122px,1fr));gap:8px;margin-top:12px}
    .g-btn{
      border-radius:11px;padding:10px 8px;font-family:inherit;font-size:11.5px;font-weight:800;
      cursor:pointer;line-height:1.35;text-align:center;border:1px solid;transition:.14s;
    }
    .g-btn:hover{filter:brightness(1.14);transform:translateY(-1px)}
    .gb-cv{background:rgba(37,99,235,.18);border-color:rgba(59,130,246,.5);color:#93c5fd}
    .gb-ats{background:rgba(168,85,247,.18);border-color:rgba(168,85,247,.5);color:#d8b4fe}
    .gb-cl{background:rgba(16,185,129,.18);border-color:rgba(16,185,129,.5);color:#6ee7b7}
    .gb-li{background:rgba(14,165,233,.18);border-color:rgba(56,189,248,.5);color:#7dd3fc}
    .gb-iv{background:rgba(217,70,239,.18);border-color:rgba(232,121,249,.5);color:#f0abfc}
    .gb-jobs{background:rgba(234,88,12,.18);border-color:rgba(251,146,60,.5);color:#fdba74}
    .gb-all{background:rgba(245,158,11,.20);border-color:rgba(251,191,36,.55);color:#fde68a}
    .log-row{background:#020617;border:1px solid rgba(51,65,85,.45);border-radius:11px;padding:10px 12px;margin-bottom:8px;display:flex;justify-content:space-between;gap:10px}
    html.light .log-row{background:#f8fafc;border-color:#e2e8f0}

    /* Toast */
    #toast{
      position:fixed;bottom:22px;left:50%;transform:translateX(-50%) translateY(90px);
      background:#0f172a;color:#fff;border:1px solid rgba(56,189,248,.45);
      padding:10px 18px;border-radius:12px;font-size:13px;font-weight:700;
      box-shadow:0 16px 40px rgba(0,0,0,.45);z-index:99;transition:transform .25s ease;pointer-events:none;
    }
    #toast.show{transform:translateX(-50%) translateY(0)}

    /* Print Vector A4 */
    @page{size:A4;margin:9mm 12mm}
    @media print{
      body{background:#fff!important;color:#000!important;margin:0!important;padding:0!important}
      .sidebar,.topbar,.readiness-card,.hero,.left-col,.toolbar,#tips-box,.modal-bg,#toast,.mobile-backdrop,
      .mode-cards,.entry-grid,.cv-entry-grid,.lp-nav,.app-footer,.brand-footer,header,nav,.studio-intro{display:none!important}
      .app-shell,.workspace{display:block!important;margin:0!important;padding:0!important}
      .content{padding:0!important;margin:0!important;max-width:none!important}
      .card{border:none!important;background:#fff!important;padding:0!important;box-shadow:none!important}
      #cv-sheet{box-shadow:none!important;border:none!important;border-radius:0!important;padding:0!important;min-height:0!important}
      #cv-sheet.theme-modern .cv-hero{margin:0 0 14px!important;border-radius:6px!important;-webkit-print-color-adjust:exact;print-color-adjust:exact}
    }
  </style>
</head>
<body>
  <div class="mobile-backdrop" id="backdrop" onclick="toggleSidebar(false)"></div>

  <div class="app-shell">
    <!-- Enterprise Sidebar Dock -->
    <aside class="sidebar" id="sidebar">
      <a href="/" class="brand-row" style="text-decoration:none;color:inherit">
        <div class="brand-icon">✨</div>
        <div style="min-width:0">
          <div class="brand-title">HirePath AI™</div>
          <div class="brand-sub">© 2026 د. م. محمود محمد محمود البرام</div>
        </div>
      </a>

      <div class="nav-section-lbl" data-ar="الاستوديو المهني الذكي" data-en="AI Career Studio">الاستوديو المهني الذكي</div>
      <nav class="nav-list">
        <button class="nav-item active" data-s="cv" onclick="switchStudio('cv')">
          <span class="nav-left">
            <span class="nav-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h6"/></svg></span>
            <span data-ar="استوديو السير الذاتية" data-en="CV Studio">استوديو السير الذاتية</span>
          </span>
          <span class="nav-pill ai">AI</span>
        </button>

        <button class="nav-item" data-s="ats" onclick="switchStudio('ats')">
          <span class="nav-left">
            <span class="nav-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg></span>
            <span data-ar="محلل التوافق ATS" data-en="ATS Analyzer">محلل التوافق ATS</span>
          </span>
          <span class="nav-pill ats">ATS</span>
        </button>

        <button class="nav-item" data-s="cl" onclick="switchStudio('cl')">
          <span class="nav-left">
            <span class="nav-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg></span>
            <span data-ar="مولّد خطابات التقديم" data-en="Cover Letter">مولّد خطابات التقديم</span>
          </span>
          <span class="nav-pill pdf">PDF</span>
        </button>

        <button class="nav-item" data-s="li" onclick="switchStudio('li')">
          <span class="nav-left">
            <span class="nav-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/></svg></span>
            <span data-ar="محسّن LinkedIn الشامل" data-en="LinkedIn SEO">محسّن LinkedIn الشامل</span>
          </span>
          <span class="nav-pill seo">SEO</span>
        </button>

        <button class="nav-item" data-s="jobs" onclick="switchStudio('jobs')">
          <span class="nav-left">
            <span class="nav-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2"/></svg></span>
            <span data-ar="فرص العمل المتوافقة" data-en="AI Job Matches">فرص العمل المتوافقة</span>
          </span>
          <span class="nav-pill new">NEW</span>
        </button>

        <button class="nav-item" data-s="iv" onclick="switchStudio('iv')">
          <span class="nav-left">
            <span class="nav-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2M12 19v4M8 23h8"/></svg></span>
            <span data-ar="التجهيز للانترفيو" data-en="Interview Prep">التجهيز للانترفيو</span>
          </span>
          <span class="nav-pill prep">PREP</span>
        </button>

        <button class="nav-item" data-s="pf" onclick="switchStudio('pf')">
          <span class="nav-left">
            <span class="nav-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg></span>
            <span data-ar="استوديو البورتفوليو" data-en="Portfolio Studio">استوديو البورتفوليو</span>
          </span>
          <span class="nav-pill web">WEB</span>
        </button>

        <button class="nav-item" data-s="hist" onclick="switchStudio('hist')">
          <span class="nav-left">
            <span class="nav-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5M12 7v5l4 2"/></svg></span>
            <span data-ar="جلساتي ومخرجاتي" data-en="My History">جلساتي ومخرجاتي</span>
          </span>
          <span class="nav-pill">LOG</span>
        </button>

        <div id="admin-nav-section" style="display:none;margin-top:10px;padding-top:10px;border-top:1px solid var(--border);flex-direction:column;gap:6px">
          <div class="nav-section-lbl" style="color:#fbbf24" data-ar="إدارة المنصة (Admin)" data-en="Platform Admin">إدارة المنصة (Admin)</div>
          <button class="nav-item" data-s="crm" onclick="switchStudio('crm')">
            <span class="nav-left">
              <span class="nav-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/></svg></span>
              <span data-ar="المشتركين والعملاء" data-en="Subscribers CRM">المشتركين والعملاء</span>
            </span>
            <span class="nav-pill new">CRM</span>
          </button>
          <button class="nav-item" data-s="rbac" onclick="switchStudio('rbac')">
            <span class="nav-left">
              <span class="nav-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg></span>
              <span data-ar="الأدوار والصلاحيات" data-en="Roles & RBAC">الأدوار والصلاحيات</span>
            </span>
            <span class="nav-pill prep">RBAC</span>
          </button>
          <button class="nav-item" data-s="msgs" onclick="switchStudio('msgs')">
            <span class="nav-left">
              <span class="nav-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg></span>
              <span data-ar="رسائل التواصل" data-en="Contact Inbox">رسائل التواصل</span>
            </span>
            <span class="nav-pill seo">MSG</span>
          </button>
        </div>
      </nav>

      <div class="sidebar-footer">
        <div class="status-card">
          <div class="st-row">
            <span style="display:flex;align-items:center;gap:7px;font-weight:700"><span class="dot" id="db-dot"></span><span data-ar="قاعدة البيانات متصلة" data-en="Database Live">قاعدة البيانات متصلة</span></span>
            <span style="font-family:var(--font-en);font-weight:800;color:#38bdf8;font-size:10.5px">Neon Postgres</span>
          </div>
          <div class="st-row">
            <span style="display:flex;align-items:center;gap:7px;font-weight:700"><span class="dot warn" id="ai-dot"></span><span id="ai-status-lbl" data-ar="جارٍ فحص AI..." data-en="Checking AI...">جارٍ فحص AI...</span></span>
            <span id="ai-keys-lbl" style="font-family:var(--font-en);font-size:10.5px;color:var(--muted)">—</span>
          </div>
          <div class="role-chip" id="role-chip">الوضع المجاني • Edge Runtime</div>
        </div>
        <div class="copy-note">تطوير وملكية: د. م. محمود محمد محمود البرام © 2026</div>
      </div>
    </aside>

    <!-- Main Workspace -->
    <div class="main">
      <header class="topbar" style="padding:10px 12px;flex-wrap:nowrap;overflow-x:auto;justify-content:space-between;gap:6px">
        <div class="topbar-group" style="flex-wrap:nowrap;gap:6px">
          <button class="btn btn-sm mobile-menu-btn" onclick="toggleSidebar(true)">☰</button>
          <div class="theme-pills" id="theme-pills" style="height:34px;align-items:center;border-radius:999px;padding:2px 3px;background:rgba(2,6,23,.72);border-color:rgba(51,65,85,.7);flex-shrink:0;white-space:nowrap">
            <button data-t="dark" class="active" style="padding:4px 9px;border-radius:999px;font-size:11px;white-space:nowrap" onclick="setTheme('dark')">🌙 ليلي</button>
            <button data-t="light" style="padding:4px 9px;border-radius:999px;font-size:11px;white-space:nowrap" onclick="setTheme('light')">☀️ نهاري</button>
            <button data-t="creative" style="padding:4px 9px;border-radius:999px;font-size:11px;white-space:nowrap" onclick="setTheme('creative')">🎨 إبداعي</button>
          </div>
          <button class="btn btn-sm" id="btn-lang" style="height:34px;border-radius:999px;padding:0 10px;font-size:11px;background:rgba(15,23,42,.85);border-color:rgba(51,65,85,.7)" onclick="toggleLang()">🌐 English</button>
          <button class="btn btn-sm" id="btn-ai-settings" style="display:none;height:34px;border-radius:11px;padding:0 10px;font-size:11px;background:rgba(15,23,42,.85);border-color:rgba(51,65,85,.7)" onclick="openModal('ai-modal')" data-ar="⚙️ إعدادات الذكاء الاصطناعي" data-en="⚙️ AI Settings">⚙️ إعدادات الذكاء الاصطناعي</button>
          <button class="btn btn-gold btn-sm" style="height:34px;border-radius:11px;padding:0 11px;font-size:11px" onclick="openPlansModal()" data-ar="💎 الباقات والتسعير" data-en="💎 Plans & Pricing">💎 الباقات والتسعير</button>
        </div>
        <div class="topbar-group" style="flex-wrap:nowrap;gap:6px">
          <button class="btn btn-role btn-sm" id="user-role-btn" style="display:none;height:36px;border-radius:11px;padding:2px 10px;line-height:1.12;text-align:start;background:linear-gradient(90deg,rgba(79,70,229,.34),rgba(37,99,235,.26));border-color:rgba(99,102,241,.55)" onclick="openModal('pw-modal')"></button>
          <button class="btn btn-sm" id="btn-pw" style="display:none;height:34px;border-radius:11px;padding:0 10px;font-size:11px;background:rgba(15,23,42,.85);border-color:rgba(51,65,85,.7)" onclick="openModal('pw-modal')" data-ar="🔑 كلمة المرور" data-en="🔑 Password">🔑 كلمة المرور</button>
          <button class="btn btn-primary btn-sm" id="btn-auth" style="height:34px;border-radius:11px;padding:0 13px;font-size:11.5px" onclick="openAuth()" data-ar="تسجيل الدخول" data-en="Sign In">تسجيل الدخول</button>
          <button class="btn btn-sm" id="btn-logout" style="display:none;height:34px;border-radius:11px;padding:0 10px;font-size:11px;background:rgba(15,23,42,.85);border-color:rgba(51,65,85,.7);color:#cbd5e1" onclick="logout()" data-ar="↪ تسجيل الخروج" data-en="↪ Logout">↪ تسجيل الخروج</button>
        </div>
      </header>

      <div class="content">
        <!-- Career Readiness Bar -->
        <section class="readiness-card">
          <div class="readiness-info">
            <div class="readiness-pct" id="r-pct">0%</div>
            <div style="flex:1">
              <div style="font-size:13px;font-weight:800" data-ar="مؤشر الجاهزية المهنية الشاملة" data-en="Career Readiness Score">مؤشر الجاهزية المهنية الشاملة</div>
              <div class="readiness-track"><div class="readiness-fill" id="r-fill"></div></div>
            </div>
          </div>
          <div class="readiness-steps">
            <span class="r-step" id="rs-cv">سيرة (+25%)</span>
            <span class="r-step" id="rs-ats">فحص ATS (+20%)</span>
            <span class="r-step" id="rs-li">LinkedIn (+20%)</span>
            <span class="r-step" id="rs-pf">بورتفوليو (+20%)</span>
            <span class="r-step" id="rs-iv">انترفيو (+15%)</span>
          </div>
        </section>

        <!-- Hero Headline (dynamically updated per active studio) -->
        <section class="hero" id="section-hero">
          <div style="display:flex;align-items:center;justify-content:center;gap:10px;flex-wrap:wrap;margin-bottom:8px">
            <span class="hero-badge" id="hero-badge" style="margin:0">● تصدير 4 نسخ متكاملة: وورد (عربي/إنجليزي) وبي دي إف (عربي/إنجليزي)</span>
            <button class="btn btn-gold btn-sm" onclick="openModal('guide-modal')" data-ar="📖 دليل الاستخدام" data-en="📖 User Guide">📖 دليل الاستخدام</button>
          </div>
          <h1 id="hero-title">صناعة السير الذاتية التنفيذية بمعايير عالمية متكاملة</h1>
          <p id="hero-sub">اختر الطريقة الأنسب لك: استطلاع رأي مهني مقسم إلى الأقسام المعتمدة عالمياً، أو رفع ملف وورد أو بي دي إف مع التحليل الذكي وبناء كافة مستنداتك المهنية.</p>
        </section>

        <!-- Two Big Entry Mode Cards (exact Railway order: Survey right/active, Upload left) -->
        <section class="entry-cards" id="entry-cards">
          <button class="entry-card active" id="mode-survey-btn" onclick="setInputMode('survey')">
            <span class="entry-ico"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 7h8M8 11h8M8 15h5"/></svg></span>
            <span><strong data-ar="استطلاع رأي مهني معتمد عالمياً" data-en="Guided Career Survey">استطلاع رأي مهني معتمد عالمياً</strong><small data-ar="أقسام تفصيلية تضمن اكتمال بيانات فحص السير الذاتية بنسبة 100%" data-en="Structured form for 100% ATS-complete profiles">أقسام تفصيلية تضمن اكتمال بيانات فحص السير الذاتية بنسبة 100%</small></span>
          </button>
          <button class="entry-card" id="mode-upload-btn" onclick="setInputMode('upload')">
            <span class="entry-ico"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg></span>
            <span><strong data-ar="رفع ملف وورد أو بي دي إف" data-en="Upload Word or PDF File">رفع ملف وورد أو بي دي إف</strong><small data-ar="استخراج ذكي مع فحص الفجوات وتدقيق البيانات الناقصة" data-en="Smart client-side extraction with gap review">استخراج ذكي مع فحص الفجوات وتدقيق البيانات الناقصة</small></span>
          </button>
        </section>

        <!-- Two-Column Workspace -->
        <section class="workspace" id="workspace-grid">
          <!-- Input Column -->
          <div class="card left-col" id="input-card">
            <div class="card-head">
              <h2 class="card-title" id="panel-title">استوديو السير الذاتية</h2>
              <span class="tag" data-ar="معالجة آمنة بالمتصفح" data-en="Client-Side Parsing">معالجة آمنة بالمتصفح</span>
            </div>

            <div id="upload-mode-wrap">
            <label class="dropzone" id="dropzone" for="cv-file">
              <div class="drop-icon"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg></div>
              <strong data-ar="اسحب وأفلت ملف السيرة الذاتية هنا أو اضغط للاختيار" data-en="Drag & drop your CV here or click to browse">اسحب وأفلت ملف السيرة الذاتية هنا أو اضغط للاختيار</strong>
              <small data-ar="يدعم PDF و Word (.docx) و TXT — يُقرأ داخل جهازك مجاناً" data-en="Supports PDF, DOCX & TXT — parsed locally in your browser">يدعم PDF و Word (.docx) و TXT — يُقرأ داخل جهازك مجاناً</small>
            </label>
            <input type="file" id="cv-file" accept=".pdf,.docx,.txt" style="display:none" onchange="handleFile(this.files[0])" />
            </div>

            <div id="survey-mode-wrap" style="display:none;background:var(--surface-2);border:1px solid var(--border);border-radius:14px;padding:12px;margin-bottom:10px">
              <div class="grid2">
                <div><label class="fl" style="margin-top:0">الاسم الكامل</label><input id="sv-name" placeholder="أحمد محمد" /></div>
                <div><label class="fl" style="margin-top:0">المسمى الحالي</label><input id="sv-title" placeholder="Network Engineer" /></div>
              </div>
              <div class="grid2">
                <div><label class="fl">البريد / الهاتف</label><input id="sv-contact" placeholder="email@domain.com | +20..." /></div>
                <div><label class="fl">الموقع</label><input id="sv-loc" placeholder="Cairo, Egypt" /></div>
              </div>
              <label class="fl">أهم الخبرات والإنجازات</label>
              <textarea id="sv-exp" style="min-height:70px" placeholder="الشركة، الفترة، أبرز 3 إنجازات رقمية..."></textarea>
              <label class="fl">المهارات والشهادات والمؤهل العلمي</label>
              <textarea id="sv-edu" style="min-height:60px" placeholder="بكالوريوس، شهادات CCNA/PMP، مهارات..."></textarea>
              <button type="button" class="btn btn-ok btn-sm" style="width:100%;margin-top:8px" onclick="applySurveyToText()">✓ تعبئة البيانات داخل المحرر</button>
            </div>

            <label class="fl" for="raw-text">
              <span data-ar="نص السيرة الذاتية / بياناتك المهنية" data-en="CV Text / Career Summary">نص السيرة الذاتية / بياناتك المهنية</span>
              <span class="char-cnt" id="char-cnt">0 chars</span>
            </label>
            <textarea id="raw-text" oninput="updateCharCount()" placeholder="الاسم الكامل، المسمى الوظيفي، الخبرات، الإنجازات الرقمية، المهارات، المؤهلات العلمية..."></textarea>

            <div id="f-jd" class="extra-field">
              <label class="fl" for="jd-text"><span data-ar="الوصف الوظيفي (Job Description)" data-en="Job Description">الوصف الوظيفي (Job Description)</span></label>
              <textarea id="jd-text" style="min-height:110px" placeholder="الصق إعلان الوظيفة هنا لمقارنة المهارات والكلمات المفتاحية..."></textarea>
            </div>

            <div id="f-company" class="extra-field grid2">
              <div>
                <label class="fl" for="company-name"><span data-ar="اسم الشركة" data-en="Company">اسم الشركة</span></label>
                <input id="company-name" placeholder="Vodafone / Microsoft" />
              </div>
              <div>
                <label class="fl" for="cl-tone"><span data-ar="نبرة الخطاب" data-en="Tone">نبرة الخطاب</span></label>
                <select id="cl-tone">
                  <option value="Executive">تنفيذية (Executive)</option>
                  <option value="Confident">واثقة (Confident)</option>
                  <option value="Warm">مهنية ودودة (Warm)</option>
                </select>
              </div>
            </div>

            <div id="f-jobs" class="extra-field grid2">
              <div>
                <label class="fl" for="job-loc"><span>المدينة / الدولة</span></label>
                <input id="job-loc" placeholder="Egypt / UAE / Remote" />
              </div>
              <div>
                <label class="fl" for="job-mode"><span>نمط العمل</span></label>
                <select id="job-mode">
                  <option value="Any">الكل (Any)</option>
                  <option value="Remote">عن بُعد (Remote)</option>
                  <option value="Hybrid">هجين (Hybrid)</option>
                  <option value="Onsite">حضوري (Onsite)</option>
                </select>
              </div>
            </div>

            <div id="f-fullname" class="extra-field">
              <label class="fl" for="pf-name"><span data-ar="الاسم الإنجليزي لرابط البورتفوليو" data-en="Name for Portfolio URL">الاسم الإنجليزي لرابط البورتفوليو</span></label>
              <input id="pf-name" placeholder="Mahmoud Albarram" />
            </div>

            <div class="grid2">
              <div>
                <label class="fl" for="target-role"><span data-ar="الوظيفة المستهدفة" data-en="Target Role">الوظيفة المستهدفة</span></label>
                <input id="target-role" placeholder="Senior Engineer" />
              </div>
              <div>
                <label class="fl" for="cv-lang"><span data-ar="لغة المخرجات" data-en="Output Language">لغة المخرجات</span></label>
                <select id="cv-lang">
                  <option value="ar">العربية (RTL)</option>
                  <option value="en">English (LTR)</option>
                  <option value="both">حسب المصدر</option>
                </select>
              </div>
            </div>

            <div id="ai-model-wrap" style="display:none">
            <label class="fl" for="ai-model"><span data-ar="نموذج الذكاء الاصطناعي" data-en="AI Model">نموذج الذكاء الاصطناعي</span></label>
            <select id="ai-model">
              <option value="gemini-3.5-flash">gemini-3.5-flash (Standard — Fast)</option>
              <option value="gemini-3.8-flash">gemini-3.8-flash (Latest)</option>
              <option value="gemini-3.5-flash-lite">gemini-3.5-flash-lite (Cost-Effective)</option>
              <option value="gemini-2.5-pro">gemini-2.5-pro (Pro — High Accuracy)</option>
            </select>
            </div>

            <button class="btn btn-primary" id="btn-run" style="width:100%;margin-top:16px;padding:12px;font-size:13.5px" onclick="runStudio()">
              ✨ هندسة السيرة الذاتية بالذكاء الاصطناعي
            </button>

            <div class="stepper" id="stepper">
              <div class="step-row" id="st-1"><span>1. استخراج وتدقيق مدخلات السيرة الذاتية</span><span id="st-1-i">•</span></div>
              <div class="step-row" id="st-2"><span>2. التحليل والهندسة عبر Gemini AI</span><span id="st-2-i">•</span></div>
              <div class="step-row" id="st-3"><span>3. تطبيق معايير ATS والهيكل التنفيذي</span><span id="st-3-i">•</span></div>
              <div class="step-row" id="st-4"><span>4. تجهيز المعاينة والتصدير وحفظ السجل</span><span id="st-4-i">•</span></div>
            </div>

            <div class="alert" id="status-box"></div>
          </div>

          <!-- Output Column -->
          <div class="card" id="output-card">
            <!-- CV Pane -->
            <div id="pane-cv" class="pane active">
              <div class="toolbar">
                <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
                  <strong style="font-size:15px" data-ar="معاينة السيرة الذاتية (A4 ATS)" data-en="Live A4 Resume Preview">معاينة السيرة الذاتية (A4 ATS)</strong>
                  <span id="score-pill" class="pill-score" style="display:none">ATS: --%</span>
                </div>
                <div class="topbar-group">
                  <select id="cv-theme" onchange="applyCVTheme()" style="width:auto;padding:6px 10px;font-size:12px">
                    <option value="classic">Classic Navy</option>
                    <option value="modern">Modern Executive</option>
                  </select>
                  <button class="btn btn-ok btn-sm" id="btn-pdf" disabled onclick="printCvSheet()">🖨️ تحميل PDF</button>
                  <button class="btn btn-sm" id="btn-word" disabled onclick="exportWord()">📝 Word (.doc)</button>
                </div>
              </div>
              <article id="cv-sheet" dir="rtl">
                <div class="empty-state">
                  <div class="empty-badge"><svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h6"/></svg></div>
                  <h3 style="margin:0 0 6px;color:#0f172a;font-size:17px" data-ar="معاينة السيرة الذاتية جاهزة" data-en="Executive Resume Preview Ready">معاينة السيرة الذاتية جاهزة</h3>
                  <p style="margin:0;font-size:13px" data-ar="ارفع ملف PDF/DOCX أو الصق بياناتك ثم اضغط زر التوليد لعرض سيرة ذاتية قياسية جاهزة للتصدير." data-en="Upload PDF/DOCX or paste your details, then click Generate to build an ATS-ready A4 resume.">ارفع ملف PDF/DOCX أو الصق بياناتك ثم اضغط زر التوليد لعرض سيرة ذاتية قياسية جاهزة للتصدير.</p>
                </div>
              </article>
              <div id="tips-box" class="subbox" style="display:none;margin-top:14px"></div>
            </div>

            <!-- ATS Pane -->
            <div id="pane-ats" class="pane">
              <div class="toolbar">
                <strong style="font-size:15px">🎯 تقرير التوافق مع الوصف الوظيفي (ATS Audit)</strong>
                <button class="btn btn-sm" onclick="window.print()">🖨️ طباعة التقرير</button>
              </div>
              <div id="ats-result"><div class="studio-empty"><div class="studio-empty-ico">🎯</div><h4>تقرير فحص التوافق جاهز للانطلاق</h4><p>أدخل نص السيرة الذاتية + الوصف الوظيفي في القائمة الجانبية ثم اضغط <strong>تحليل التوافق</strong> لعرض النسبة المئوية والفجوات وخطة التحسين الفورية.</p></div></div>
            </div>

            <!-- Cover Letter Pane -->
            <div id="pane-cl" class="pane">
              <div class="toolbar">
                <strong style="font-size:15px">✉️ خطاب التقديم التنفيذي</strong>
                <div class="topbar-group">
                  <button class="btn btn-ok btn-sm" id="btn-copy-cl" disabled onclick="copyText('cl-copy-src')">📋 نسخ الخطاب</button>
                  <button class="btn btn-sm" onclick="window.print()">🖨️ طباعة / PDF</button>
                </div>
              </div>
              <div id="cl-result"><div class="studio-empty"><div class="studio-empty-ico">✉️</div><h4>خطاب تقديم مخصّص باسم الشركة والوظيفة</h4><p>أضف اسم الشركة والمسمى الوظيفي ونبرة الخطاب ثم اضغط <strong>توليد خطاب التقديم</strong> لصياغة رسالة تنفيذية مقنعة وجاهزة للإرسال.</p></div></div>
              <textarea id="cl-copy-src" style="display:none"></textarea>
            </div>

            <!-- LinkedIn Pane -->
            <div id="pane-li" class="pane">
              <div class="toolbar">
                <strong style="font-size:15px">💼 محسّن ملف LinkedIn (SEO)</strong>
                <button class="btn btn-ok btn-sm" id="btn-copy-li" disabled onclick="copyText('li-copy-src')">📋 نسخ About</button>
              </div>
              <div id="li-result"><div class="studio-empty"><div class="studio-empty-ico">💼</div><h4>تحسين LinkedIn لمحركات بحث التوظيف</h4><p>اضغط <strong>تحسين ملف LinkedIn</strong> للحصول على 3 عناوين احترافية، قسم About جاهز للنسخ، ومهارات استراتيجية ترفع ظهورك أمام مسؤولي التوظيف.</p></div></div>
              <textarea id="li-copy-src" style="display:none"></textarea>
            </div>

            <!-- Jobs Pane -->
            <div id="pane-jobs" class="pane">
              <div class="toolbar"><strong style="font-size:15px">💼 فرص العمل المتوافقة مع سيرتك الذاتية (AI Match)</strong></div>
              <div id="jobs-result"><div class="studio-empty"><div class="studio-empty-ico">🔍</div><h4>محرك ترشيح الوظائف الذكي</h4><p>أدخل سيرتك الذاتية واختر الدولة ونمط العمل ثم اضغط <strong>اكتشف أفضل الوظائف</strong> لاقتراح أنسب المسميات مع روابط بحث مباشرة على LinkedIn وWuzzuf.</p></div></div>
            </div>

            <!-- Interview Pane -->
            <div id="pane-iv" class="pane">
              <div class="toolbar">
                <strong style="font-size:15px">🎤 استوديو التجهيز للمقابلات الشخصية (HR &amp; Technical)</strong>
                <button class="btn btn-sm" onclick="window.print()">🖨️ طباعة التحضير</button>
              </div>
              <div id="iv-result"><div class="studio-empty"><div class="studio-empty-ico">🎤</div><h4>محاكي المقابلات وإجابات STAR</h4><p>أدخل سيرتك الذاتية والوظيفة المستهدفة للحصول على عرض تعريفي 60 ثانية، أسئلة HR وفنية مستهدفة، وإجابات نموذجية مقنعة.</p></div></div>
            </div>

            <!-- Portfolio Pane -->
            <div id="pane-pf" class="pane">
              <div class="toolbar"><strong style="font-size:15px">🌐 استوديو البورتفوليو الشخصي (رابط حي على Cloudflare)</strong></div>
              <div id="pf-result"><div class="studio-empty"><div class="studio-empty-ico">🌐</div><h4>حوّل سيرتك إلى موقع شخصي حي</h4><p>اضغط <strong>بناء موقع البورتفوليو</strong> لإنشاء صفحة شخصية عصرية ومتجاوبة مع الجوال مستضافة مجاناً على رابط عام مباشر.</p></div></div>
            </div>

            <!-- History Pane -->
            <div id="pane-hist" class="pane">
              <div class="toolbar">
                <strong style="font-size:15px">🕘 جلساتي ومخرجاتي المحفوظة (Neon Postgres)</strong>
                <button class="btn btn-sm" onclick="loadHistory()">↻ تحديث</button>
              </div>
              <div id="history-list" class="history-grid"><div class="subbox"><small style="color:var(--muted)">سجّل الدخول لعرض وحفظ واسترجاع جميع مخرجاتك من قاعدة البيانات.</small></div></div>
            </div>

            <!-- Admin CRM Pane (100% matched to Railway Screenshots 1 & 2) -->
            <div id="pane-crm" class="pane">
              <div class="admin-hero">
                <div>
                  <span class="tag" style="margin-bottom:6px;display:inline-block">🗄️ قاعدة بيانات المشتركين الحية — Neon Postgres</span>
                  <h3>إدارة المشتركين والعملاء (نظرة عامة وتفصيلية)</h3>
                  <p>مراقبة شاملة لحالة الاشتراكات، الإيرادات، الاستهلاك، والملف التفصيلي الكامل لكل مشترك على حدة.</p>
                </div>
                <div class="topbar-group">
                  <button class="btn btn-sm" onclick="loadCRM()">🔄 تحديث البيانات</button>
                  <button class="btn btn-ok btn-sm" onclick="openModal('sub-modal')">👤+ إضافة مشترك جديد</button>
                </div>
              </div>

              <div class="crm-alert-box">
                <div class="crm-alert-head">
                  <strong style="font-size:13.5px;color:#fcd34d">● 🧾 مدفوعات بانتظار المراجعة والتفعيل</strong>
                  <button class="btn btn-sm" onclick="loadCRM()">↻ تحديث</button>
                </div>
                <div style="text-align:center;color:var(--muted);font-size:12.5px;padding:6px 0">✅ لا توجد مدفوعات معلقة حالياً</div>
              </div>

              <div class="crm-alert-box cyan">
                <div class="crm-alert-head">
                  <strong style="font-size:13.5px;color:#7dd3fc">● 📨 رسائل العملاء الواردة (صندوق البريد الإداري)</strong>
                  <button class="btn btn-sm" onclick="loadCRM()">↻ تحديث</button>
                </div>
                <div id="crm-msgs-preview" style="font-size:12.5px;color:var(--muted);text-align:center;padding:4px 0">لا توجد رسائل عملاء واردة حالياً</div>
              </div>

              <div id="crm-kpis" class="kpi-grid"></div>

              <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:10px;flex-wrap:wrap">
                <strong style="font-size:13.5px">👥 قائمة المشتركين والعملاء</strong>
                <input id="crm-search" oninput="renderCRMTable()" placeholder="🔎 بحث بالاسم أو البريد أو اسم المستخدم..." style="width:260px;padding:7px 12px;font-size:12px" />
              </div>
              <div class="crm-tbl-wrap">
                <div id="crm-cards"></div>
              </div>
            </div>

            <!-- Admin RBAC Pane -->
            <div id="pane-rbac" class="pane">
              <div class="admin-hero">
                <div>
                  <h3>🛡️ إدارة الأدوار والصلاحيات (RBAC)</h3>
                  <p>تخصيص صلاحيات كل دور وظيفي في المنصة (مدير النظام، مشترك احترافي PRO، مستخدم أساسي).</p>
                </div>
                <button class="btn btn-sm" onclick="loadRBAC()">↻ تحديث</button>
              </div>
              <div id="rbac-list" class="rbac-grid"></div>
            </div>

            <!-- Admin Contact Messages Pane -->
            <div id="pane-msgs" class="pane">
              <div class="admin-hero">
                <div>
                  <h3>📨 صندوق رسائل التواصل الواردة</h3>
                  <p>كافة الاستفسارات وطلبات الباقات المرسَلة من نموذج «تواصل معنا» في صفحة الهبوط.</p>
                </div>
                <button class="btn btn-sm" onclick="loadMessages()">↻ تحديث</button>
              </div>
              <div id="msgs-list" class="sub-grid"></div>
            </div>
          </div>
        </section>

        <footer class="app-footer">
          <span>© 2026 <strong>HirePath AI™</strong> — جميع حقوق الملكية والتطوير محفوظة لـ د. م. محمود محمد محمود البرام</span>
          <div style="display:flex;gap:14px;flex-wrap:wrap">
            <a href="/">الرئيسية</a>
            <a href="javascript:void(0)" onclick="openPlansModal()">الباقات والتسعير</a>
            <a href="javascript:void(0)" onclick="openModal('guide-modal')">دليل الاستخدام</a>
            <a href="/login">بوابة الدخول</a>
          </div>
        </footer>
      </div>
    </div>
  </div>

  <!-- Auth Modal -->
  <div class="modal-bg" id="auth-modal">
    <div class="modal">
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px">
        <h3 id="auth-title" style="margin:0;font-size:18px">تسجيل الدخول</h3>
        <button class="btn btn-sm" onclick="closeAuth()" style="padding:4px 9px">✕</button>
      </div>
      <div class="auth-tabs">
        <button id="tab-login" class="active" onclick="setAuthMode('login')">دخول</button>
        <button id="tab-reg" onclick="setAuthMode('register')">حساب جديد</button>
      </div>
      <div id="reg-name-wrap" style="display:none">
        <label class="fl">الاسم الكامل</label>
        <input id="auth-name" placeholder="مثال: محمود البرام" />
      </div>
      <label class="fl">البريد الإلكتروني</label>
      <input id="auth-email" type="email" placeholder="name@example.com" />
      <label class="fl">كلمة المرور</label>
      <input id="auth-pass" type="password" placeholder="••••••" />
      <div class="alert err" id="auth-err"></div>
      <button class="btn btn-primary" style="width:100%;margin-top:14px;padding:11px" onclick="submitAuth()">متابعة</button>
    </div>
  </div>

  <!-- Change Password Modal -->
  <div class="modal-bg" id="pw-modal">
    <div class="modal">
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px">
        <h3 style="margin:0;font-size:17px">🔑 تغيير كلمة المرور</h3>
        <button class="btn btn-sm" onclick="closeModal('pw-modal')" style="padding:4px 9px">✕</button>
      </div>
      <label class="fl">كلمة المرور الحالية</label>
      <input id="pw-current" type="password" placeholder="••••••" />
      <label class="fl">كلمة المرور الجديدة (6 أحرف على الأقل)</label>
      <input id="pw-new" type="password" placeholder="••••••" />
      <div class="alert err" id="pw-msg"></div>
      <button class="btn btn-primary" style="width:100%;margin-top:14px;padding:11px" onclick="submitChangePassword()">حفظ كلمة المرور الجديدة</button>
    </div>
  </div>

  <!-- AI Settings Modal -->
  <div class="modal-bg" id="ai-modal">
    <div class="modal">
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px">
        <h3 style="margin:0;font-size:17px">⚙️ إعدادات محرك الذكاء الاصطناعي</h3>
        <button class="btn btn-sm" onclick="closeModal('ai-modal')" style="padding:4px 9px">✕</button>
      </div>
      <label class="fl">النموذج الافتراضي (Default Gemini Model)</label>
      <select id="modal-ai-model">
        <option value="gemini-3.5-flash">gemini-3.5-flash (Standard)</option>
        <option value="gemini-3.8-flash">gemini-3.8-flash (Latest)</option>
        <option value="gemini-3.5-flash-lite">gemini-3.5-flash-lite (Cost-Effective)</option>
        <option value="gemini-2.5-pro">gemini-2.5-pro (Pro / High Accuracy)</option>
      </select>
      <p style="font-size:11.5px;color:var(--muted);line-height:1.6;margin:10px 0 0">تُحفظ مفاتيح Gemini بأمان مشفّراً داخل <strong>Cloudflare Encrypted Secrets</strong> مع تدوير تلقائي بين المفاتيح عند الضغط.</p>
      <button class="btn btn-primary" style="width:100%;margin-top:14px;padding:11px" onclick="saveAISettings()">حفظ الإعدادات</button>
    </div>
  </div>

  <!-- Plans & Pricing Modal (PIXEL-MATCHED to Railway Pay-As-You-Go Screenshot) -->
  <div class="modal-bg" id="plans-modal">
    <div class="pricing-modal">
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px">
        <button class="pricing-back" onclick="closeModal('plans-modal')">← العودة للمنصة</button>
        <button class="btn btn-sm" onclick="closeModal('plans-modal')" style="border-radius:999px;width:34px;height:34px;padding:0">✕</button>
      </div>
      <div style="text-align:center">
        <div class="pricing-pill">💎 التسعير الفوري بالقطعة</div>
        <h2 style="margin:0;font-size:clamp(22px,3vw,30px);font-weight:900;color:var(--text)">اختر النموذج الأنسب لأهدافك المهنية</h2>
        <p style="margin:6px 0 0;font-size:13px;color:var(--muted)">خدمات فورية بالقطعة (Pay-As-You-Go) بدون أي التزام دوري</p>
        <div id="plans-promo" class="pricing-promo" style="display:none"><span class="promo-chip">خصم 50% الآن</span><span id="plans-promo-txt"></span></div>
        <div><span class="micro-banner">⚡ خدمات فردية بالقطعة (Micro-transactions)</span></div>
      </div>
      <div id="services-wrap" class="pay-grid"></div>
      <div id="bundles-wrap" style="margin-top:26px"></div>
    </div>
  </div>

  <!-- Full Subscriber Detail Modal (100% matched to Railway Screenshots 3 & 4) -->
  <div class="modal-bg" id="sub-detail-modal">
    <div class="detail-modal">
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:14px">
        <button class="btn btn-sm" style="border-radius:999px;border-color:rgba(16,185,129,.4);color:#34d399" onclick="closeModal('sub-detail-modal')">← العودة للقائمة الرئيسية</button>
        <button class="btn btn-sm" style="border-radius:999px;width:34px;height:34px;padding:0" onclick="closeModal('sub-detail-modal')">✕</button>
      </div>
      <div id="sub-detail-body"><small style="color:var(--muted)">جارٍ التحميل...</small></div>
    </div>
  </div>

  <!-- Add Subscriber Modal (Admin CRM) -->
  <div class="modal-bg" id="sub-modal">
    <div class="modal">
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px">
        <h3 style="margin:0;font-size:17px">➕ إضافة مشترك جديد</h3>
        <button class="btn btn-sm" onclick="closeModal('sub-modal')" style="padding:4px 9px">✕</button>
      </div>
      <label class="fl">الاسم الكامل *</label>
      <input id="sub-name" placeholder="الاسم الكامل" />
      <label class="fl">البريد الإلكتروني *</label>
      <input id="sub-email" type="email" placeholder="user@example.com" />
      <div class="grid2">
        <div><label class="fl">اسم المستخدم</label><input id="sub-user" placeholder="اختياري" /></div>
        <div><label class="fl">كلمة المرور</label><input id="sub-pass" placeholder="HirePath@2027" /></div>
      </div>
      <div class="grid2">
        <div><label class="fl">الدور</label><select id="sub-role"><option value="basic">Basic</option><option value="pro">PRO</option><option value="admin">Admin</option></select></div>
        <div><label class="fl">الهاتف</label><input id="sub-phone" placeholder="+20..." /></div>
      </div>
      <div class="alert err" id="sub-err"></div>
      <button class="btn btn-primary" style="width:100%;margin-top:14px;padding:11px" onclick="createSubscriber()">حفظ المشترك</button>
    </div>
  </div>

  <!-- User Guide Modal -->
  <div class="modal-bg" id="guide-modal">
    <div class="modal" style="max-width:600px">
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px">
        <h3 style="margin:0;font-size:18px">📖 دليل استخدام المنصة</h3>
        <button class="btn btn-sm" onclick="closeModal('guide-modal')" style="padding:4px 9px">✕</button>
      </div>
      <ol style="font-size:13px;line-height:1.85;color:var(--text-soft);padding-inline-start:20px;margin:0">
        <li><strong>تسجيل الدخول:</strong> أنشئ حسابك لحفظ كل مخرجاتك في قاعدة بيانات <strong>Neon Postgres</strong>.</li>
        <li><strong>إدخال البيانات:</strong> اسحب ملف PDF/DOCX (يُقرأ داخل متصفحك) أو اختر <strong>استطلاع الرأي المهني</strong>.</li>
        <li><strong>استوديو السيرة الذاتية:</strong> اختر القالب (Classic أو Modern) ثم حمّل <strong>PDF فيكتوري</strong> أو <strong>Word</strong>.</li>
        <li><strong>محلل ATS:</strong> الصق الوصف الوظيفي لمعرفة نسبة التوافق والكلمات المفتاحية الناقصة.</li>
        <li><strong>خطاب التقديم + LinkedIn + فرص العمل + الانترفيو:</strong> جميعها تُولَّد من نفس البيانات في ثوانٍ.</li>
        <li><strong>البورتفوليو الحي:</strong> أنشئ موقعك الشخصي على رابط عام مجاني مباشر داخل Cloudflare.</li>
      </ol>
      <button class="btn btn-primary" style="width:100%;margin-top:16px" onclick="closeModal('guide-modal')">فهمت، ابدأ الآن</button>
    </div>
  </div>

  <div id="toast"></div>

<script>
if (window.pdfjsLib) {
  pdfjsLib.GlobalWorkerOptions.workerSrc = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';
}

let activeStudio='cv', authMode='login', currentUser=null, currentCV=null, uiLang='ar';
let authToken = localStorage.getItem('hp_cf_token') || '';
const doneMap = JSON.parse(localStorage.getItem('hp_cf_done') || '{}');

const STUDIO_META = {
  cv:   {
    ar:'استوديو السير الذاتية', en:'CV Studio', btn:'✨ هندسة السيرة الذاتية بالذكاء الاصطناعي',
    badgeAr:'● تصدير 4 نسخ متكاملة: وورد (عربي/إنجليزي) وبي دي إف (عربي/إنجليزي)',
    badgeEn:'● Export Vector PDF & Word (Arabic & English)',
    h1Ar:'صناعة السير الذاتية التنفيذية بمعايير عالمية متكاملة',
    h1En:'Executive Resume Architecture Built for Global ATS',
    subAr:'اختر الطريقة الأنسب لك: استطلاع رأي مهني مقسم إلى الأقسام المعتمدة عالمياً، أو رفع ملف وورد أو بي دي إف مع التحليل الذكي وبناء كافة مستنداتك المهنية.',
    subEn:'Choose your path: structured global career survey, or upload PDF/DOCX for instant ATS engineering.',
  },
  ats:  {
    ar:'محلل التوافق ATS', en:'ATS Analyzer', btn:'🎯 تحليل التوافق مع الوصف الوظيفي',
    badgeAr:'🎯 محلل التوافق مع الوصف الوظيفي — مدعوم بالذكاء الاصطناعي',
    badgeEn:'🎯 AI Job Match & Keyword Cloud Analyzer',
    h1Ar:'محلل التوافق مع الوصف الوظيفي (نظام الفحص الذكي)',
    h1En:'ATS Compatibility & Keyword Gap Analyzer',
    subAr:'أضف الوصف الوظيفي وقيّم مدى توافق سيرتك الذاتية مع متطلبات الوظيفة بنسبة مئوية دقيقة مع خريطة تحسين فورية للوصول لنسبة 100%.',
    subEn:'Compare your resume against any job description with a precise match score and actionable gap closure plan.',
  },
  cl:   {
    ar:'مولّد خطابات التقديم', en:'Cover Letter', btn:'✉️ توليد خطاب التقديم المخصص',
    badgeAr:'✉️ استوديو خطابات التقديم التنفيذية',
    badgeEn:'✉️ Executive Cover Letter Studio',
    h1Ar:'مولّد خطابات التقديم الاحترافية المخصّصة لكل وظيفة',
    h1En:'Tailored Executive Cover Letter Generator',
    subAr:'أنشئ خطاب تقديم مقنعاً ومخصصاً باسم الشركة والمسمى الوظيفي بنبرة احترافية متوافقة تماماً مع خبراتك الحقيقية.',
    subEn:'Generate persuasive, role-specific cover letters grounded strictly in your real career achievements.',
  },
  li:   {
    ar:'محسّن LinkedIn الشامل', en:'LinkedIn SEO', btn:'💼 تحسين ملف LinkedIn بالـ SEO',
    badgeAr:'💼 تحسين محركات البحث لملف LinkedIn (Recruiter SEO)',
    badgeEn:'💼 LinkedIn Recruiter SEO Optimizer',
    h1Ar:'محسّن ملف LinkedIn الشامل لزيادة ظهورك أمام مسؤولي التوظيف',
    h1En:'Comprehensive LinkedIn Profile & SEO Optimizer',
    subAr:'احصل على 3 عناوين مهنية جذابة، قسم نبذة عني (About) جاهز للنسخ، ومهارات استراتيجية ترفع فرص تواصلك مع الشركات.',
    subEn:'Get 3 SEO headlines, a copy-ready About section, and recruiter-targeted skill upgrades.',
  },
  jobs: {
    ar:'فرص العمل المتوافقة', en:'AI Job Matches', btn:'💼 اكتشف أفضل الوظائف المتوافقة',
    badgeAr:'🔍 محرك مطابقة الوظائف الذكي',
    badgeEn:'🔍 AI Career & Job Matching Engine',
    h1Ar:'اكتشف أفضل فرص العمل المتوافقة مع خبراتك تلقائياً',
    h1En:'Smart Job Role Matching Powered by Your CV',
    subAr:'يحلل الوكيل الذكي مسارك الوظيفي ويرشّح لك أدق المسميات الوظيفية والنطاق التقديري للرواتب مع روابط بحث مباشرة على LinkedIn وWuzzuf.',
    subEn:'Discover best-fit job titles, estimated salary bands, and direct LinkedIn & Wuzzuf search links.',
  },
  iv:   {
    ar:'التجهيز للانترفيو', en:'Interview Prep', btn:'🎤 تجهيز أسئلة المقابلة وإجابات STAR',
    badgeAr:'🎤 محاكي المقابلات الشخصية (HR & Technical)',
    badgeEn:'🎤 AI Interview Coach & STAR Simulator',
    h1Ar:'التجهيز الكامل للمقابلات الشخصية مع إجابات نموذجية بطريقة STAR',
    h1En:'Executive Interview Prep with STAR Model Answers',
    subAr:'احصل على عرض تعريفي 60 ثانية، أسئلة HR وفنية مستخرجة من سيرتك الذاتية، وإجابات قيادية مقنعة مع أسئلة ذكية تطرحها على المحاوِر.',
    subEn:'Receive a 60-second pitch, tailored HR & technical questions, STAR answers, and smart questions to ask.',
  },
  pf:   {
    ar:'استوديو البورتفوليو', en:'Portfolio Studio', btn:'🌐 بناء موقع البورتفوليو الحي الآن',
    badgeAr:'🌐 استوديو مواقع البورتفوليو الشخصية (مستضافة مجاناً)',
    badgeEn:'🌐 Live Executive Portfolio Website Builder',
    h1Ar:'حوّل سيرتك الذاتية إلى موقع بورتفوليو شخصي حي خلال ثوانٍ',
    h1En:'Turn Your CV Into a Live Personal Portfolio Website',
    subAr:'أنشئ صفحة شخصية عصرية ومتجاوبة مع الجوال تُستضاف فوراً على رابط عام مجاني داخل شبكة Cloudflare لمشاركتها مع الشركات.',
    subEn:'Publish a sleek, responsive personal portfolio website hosted free on a shareable Cloudflare URL.',
  },
  hist: {
    ar:'جلساتي ومخرجاتي', en:'My History', btn:'',
    badgeAr:'🕘 الأرشيف السحابي المشفّر (Neon Postgres)',
    badgeEn:'🕘 Encrypted Cloud Output History',
    h1Ar:'جلساتي ومخرجاتي المحفوظة في السحابة',
    h1En:'Your Saved Career Documents & Audit History',
    subAr:'استعرض كافة السير الذاتية وتقارير ATS وخطابات التقديم والتحليلات التي أنجزتها واسترجعها أو احذفها في أي وقت.',
    subEn:'Browse, reopen, or delete every CV, ATS audit, cover letter, and analysis saved in D1.',
  },
  crm:  {
    ar:'المشتركين والعملاء (CRM)', en:'Subscribers CRM', btn:'',
    badgeAr:'👑 لوحة تحكم مدير المنصة — CRM',
    badgeEn:'👑 Platform Admin Console — CRM',
    h1Ar:'إدارة المشتركين والعملاء والاشتراكات',
    h1En:'Subscribers, Plans & Quota Management',
    subAr:'راقب مؤشرات الأداء، أضف مشتركين جدداً، جدّد الاشتراكات (+30 يوم متراكم)، وامنح المهام المجانية بضغطة واحدة.',
    subEn:'Track platform KPIs, manage subscribers, stack +30-day renewals, and grant free task quotas.',
  },
  rbac: {
    ar:'الأدوار والصلاحيات', en:'Roles & RBAC', btn:'',
    badgeAr:'🛡️ التحكم في الصلاحيات (Role-Based Access Control)',
    badgeEn:'🛡️ Role-Based Access Control (RBAC)',
    h1Ar:'إدارة الأدوار الوظيفية وصلاحيات الوصول',
    h1En:'Manage Roles & Access Permissions',
    subAr:'تحكّم بدقة في صلاحيات مدير النظام، المشترك الاحترافي (PRO)، والمستخدم الأساسي واحفظ التغييرات فوراً في قاعدة البيانات.',
    subEn:'Configure fine-grained permissions for Admin, PRO, and Basic roles stored directly in D1.',
  },
  msgs: {
    ar:'رسائل التواصل', en:'Contact Inbox', btn:'',
    badgeAr:'📨 صندوق رسائل الزوار والشركات',
    badgeEn:'📨 Visitor & Enterprise Contact Inbox',
    h1Ar:'رسائل التواصل والاستفسارات الواردة',
    h1En:'Incoming Contact & Inquiry Messages',
    subAr:'تابع كافة الطلبات والاستفسارات المرسلة من نموذج «تواصل معنا» في صفحة الهبوط مباشرة.',
    subEn:'Review all inquiries submitted through the landing page contact form in real time.',
  },
};

function updateSectionHero(s){
  const m = STUDIO_META[s] || STUDIO_META.cv;
  const isAr = uiLang === 'ar';
  const badge = document.getElementById('hero-badge');
  const title = document.getElementById('hero-title');
  const sub = document.getElementById('hero-sub');
  if (badge) badge.textContent = isAr ? m.badgeAr : m.badgeEn;
  if (title) title.textContent = isAr ? m.h1Ar : m.h1En;
  if (sub) sub.textContent = isAr ? m.subAr : m.subEn;
  const ec = document.getElementById('entry-cards');
  if (ec) ec.style.display = (s === 'cv') ? 'grid' : 'none';
}

function openModal(id){ document.getElementById(id)?.classList.add('show'); }
function closeModal(id){ document.getElementById(id)?.classList.remove('show'); }
function setInputMode(mode){
  document.getElementById('mode-upload-btn').classList.toggle('active', mode==='upload');
  document.getElementById('mode-survey-btn').classList.toggle('active', mode==='survey');
  document.getElementById('upload-mode-wrap').style.display = mode==='upload' ? '' : 'none';
  document.getElementById('survey-mode-wrap').style.display = mode==='survey' ? '' : 'none';
}
function applySurveyToText(){
  const parts = [
    document.getElementById('sv-name').value.trim(),
    document.getElementById('sv-title').value.trim(),
    document.getElementById('sv-contact').value.trim(),
    document.getElementById('sv-loc').value.trim(),
    '',
    document.getElementById('sv-exp').value.trim(),
    '',
    document.getElementById('sv-edu').value.trim(),
  ].filter((x,i)=> x || i===4 || i===6).join('\\n').trim();
  if(!parts){ toast('أدخل بياناتك في الاستطلاع أولاً'); return; }
  document.getElementById('raw-text').value = parts;
  updateCharCount();
  toast('تم نقل بيانات الاستطلاع إلى المحرر ✅');
}
function saveAISettings(){
  const m = document.getElementById('modal-ai-model').value;
  localStorage.setItem('hp_cf_model', m);
  document.getElementById('ai-model').value = m;
  closeModal('ai-modal');
  toast('تم حفظ النموذج: ' + m);
}
async function openPlansModal(){
  openModal('plans-modal');
  const promoEl = document.getElementById('plans-promo');
  const promoTxt = document.getElementById('plans-promo-txt');
  const bw = document.getElementById('bundles-wrap');
  const sw = document.getElementById('services-wrap');
  sw.innerHTML = '<small style="color:var(--muted)">جارٍ تحميل الخدمات...</small>';
  bw.innerHTML = '';
  const META = {
    tailor:         { ico:'◎', bg:'rgba(245,158,11,.16)', col:'#fbbf24', unit:'طلب', desc:'متوافقة مع نظام الـ ATS المعتمد في كبرى الشركات المصرية والعالمية', amber:true },
    ats:            { ico:'📄', bg:'rgba(56,189,248,.16)', col:'#38bdf8', unit:'فحص', desc:'تدقيق شامل لـ 4 محاور وخريطة تحسين للوصول إلى 100% مع تصدير تقرير PDF' },
    cover_letter:   { ico:'✉️', bg:'rgba(129,140,248,.16)', col:'#93c5fd', unit:'خطاب', desc:'صياغة خطاب تقديم A4 بالذكاء الاصطناعي مخصص للشركة والمسمى الوظيفي' },
    linkedin:       { ico:'💼', bg:'rgba(14,165,233,.16)', col:'#38bdf8', unit:'ملف', desc:'تحسين SEO شامل + 3 عناوين مهنية + قسم About جاهز للنسخ' },
    interview_prep: { ico:'🎤', bg:'rgba(217,70,239,.16)', col:'#e879f9', unit:'جلسة', desc:'أسئلة HR وفنية مخصصة مع إجابات STAR وعرض تعريفي 60 ثانية' },
    portfolio:      { ico:'🌐', bg:'rgba(16,185,129,.16)', col:'#34d399', unit:'موقع', desc:'موقع بورتفوليو شخصي متجاوب ومستضاف مجاناً على رابط حي' },
    jobs_pack:      { ico:'🔍', bg:'rgba(245,158,11,.16)', col:'#fbbf24', unit:'باقة', desc:'ترشيح 10 فرص عمل مخصصة بالذكاء الاصطناعي مع روابط بحث مباشرة' },
    egypt_jobs_pack:{ ico:'📍', bg:'rgba(59,130,246,.16)', col:'#60a5fa', unit:'باقة', desc:'5 مرات بحث فوري لوظائف مصر حسب التخصص والمدينة' },
  };
  try {
    const d = await (await fetch('/api/plans')).json();
    const hasPromo = Boolean(d.promo && d.promo.active && d.promo.discount_percent > 0);
    if (hasPromo) {
      promoEl.style.display = 'inline-flex';
      promoTxt.textContent = d.promo.label_ar || '';
    } else {
      promoEl.style.display = 'none';
      promoTxt.textContent = '';
    }
    sw.innerHTML = (d.services||[]).map(s => {
      const m = META[s.code] || { ico:'⚡', bg:'rgba(56,189,248,.15)', col:'#38bdf8', unit:'طلب', desc:'خدمة مهنية فورية بالذكاء الاصطناعي' };
      const promoHtml = (hasPromo && s.regular_price_egp > s.price_egp)
        ? '<span class="pay-old">'+s.regular_price_egp+' ج.م</span><span class="pay-off">-'+d.promo.discount_percent+'%</span>'
        : '';
      return '<div class="pay-card">'+
        '<div class="pay-ico" style="background:'+m.bg+';color:'+m.col+'">'+m.ico+'</div>'+
        '<h4>'+esc(s.name_ar)+'</h4>'+
        '<p>'+esc(m.desc)+'</p>'+
        '<div class="pay-price-row">'+
          '<span class="pay-num" style="color:'+m.col+'">'+s.price_egp+'</span>'+
          '<span style="font-size:12px;color:var(--muted)">ج.م / '+m.unit+'</span>'+
          promoHtml+
        '</div>'+
        '<button class="pay-btn'+(m.amber?' amber':'')+'" onclick="toast(\\'لطلب الخدمة تواصل عبر جروب الواتساب أو لوحة الإدارة ✅\\')">طلب الخدمة</button>'+
      '</div>';
    }).join('');
    if ((d.bundles||[]).length) {
      bw.innerHTML = '<div style="text-align:center;margin-bottom:14px"><span class="pricing-pill">📦 الباقات المجمّعة (الأعلى توفيراً)</span></div><div class="pay-grid">' +
        d.bundles.map(b => {
          const bPromo = (hasPromo && b.regular_price_egp > b.price_egp)
            ? '<span class="pay-old">'+b.regular_price_egp+' ج.م</span><span class="pay-off">-'+d.promo.discount_percent+'%</span>'
            : '';
          return '<div class="pay-card" style="'+(b.popular?'border-color:rgba(245,158,11,.55)':'')+'">'+
            '<div style="display:flex;align-items:center;justify-content:space-between"><div class="pay-ico" style="background:rgba(245,158,11,.16);color:#fbbf24">👑</div>'+(b.popular?'<span class="pay-off">الأفضل قيمة</span>':'')+'</div>'+
            '<h4>'+esc(b.name_ar)+'</h4>'+
            '<p>'+esc(b.desc_ar)+'</p>'+
            '<div class="pay-price-row">'+
              '<span class="pay-num" style="color:#fbbf24">'+b.price_egp+'</span>'+
              '<span style="font-size:12px;color:var(--muted)">ج.م</span>'+
              bPromo+
            '</div>'+
            '<button class="pay-btn amber" onclick="toast(\\'لطلب الباقة تواصل عبر جروب الواتساب أو لوحة الإدارة ✅\\')">طلب الباقة</button>'+
          '</div>';
        }).join('') + '</div>';
    }
  } catch { sw.innerHTML = '<small>تعذر تحميل الخدمات</small>'; }
}
async function submitChangePassword(){
  const msg = document.getElementById('pw-msg');
  msg.className = 'alert err';
  const r = await fetch('/api/auth/change-password', {
    method:'POST', headers:authHeaders(),
    body: JSON.stringify({
      current_password: document.getElementById('pw-current').value,
      new_password: document.getElementById('pw-new').value,
    })
  });
  const d = await r.json().catch(()=>({}));
  if(!r.ok){ msg.textContent = d.detail || 'فشل تغيير كلمة المرور'; msg.className='alert err show'; return; }
  msg.textContent = 'تم تحديث كلمة المرور بنجاح ✅'; msg.className='alert ok show';
  document.getElementById('pw-current').value=''; document.getElementById('pw-new').value='';
  setTimeout(()=>closeModal('pw-modal'), 900);
}

function toast(msg){
  const t = document.getElementById('toast');
  t.textContent = msg; t.classList.add('show');
  clearTimeout(t._tm); t._tm = setTimeout(()=>t.classList.remove('show'), 2800);
}
function toggleSidebar(open){
  document.getElementById('sidebar').classList.toggle('open', !!open);
  document.getElementById('backdrop').classList.toggle('show', !!open);
}
function setTheme(theme){
  document.documentElement.classList.remove('light','creative');
  if (theme === 'light') document.documentElement.classList.add('light');
  if (theme === 'creative') document.documentElement.classList.add('creative');
  localStorage.setItem('hp_cf_theme', theme);
  document.querySelectorAll('#theme-pills button').forEach(b => b.classList.toggle('active', b.dataset.t === theme));
}
function toggleLang(){
  uiLang = uiLang === 'ar' ? 'en' : 'ar';
  document.documentElement.dir = uiLang === 'ar' ? 'rtl' : 'ltr';
  document.documentElement.lang = uiLang;
  document.getElementById('btn-lang').textContent = uiLang === 'ar' ? '🌐 English' : '🌐 عربي';
  document.querySelectorAll('[data-ar]').forEach(el => {
    const val = el.getAttribute('data-' + uiLang);
    if (val) el.textContent = val;
  });
  document.getElementById('panel-title').textContent = STUDIO_META[activeStudio][uiLang];
  updateSectionHero(activeStudio);
}
function updateCharCount(){
  const len = (document.getElementById('raw-text').value || '').length;
  document.getElementById('char-cnt').textContent = len.toLocaleString() + ' chars';
}
function markDone(key){
  doneMap[key] = true;
  localStorage.setItem('hp_cf_done', JSON.stringify(doneMap));
  renderReadiness();
}
function renderReadiness(){
  const weights = { cv:25, ats:20, li:20, pf:20, iv:15 };
  let total = 0;
  Object.entries(weights).forEach(([k,w]) => {
    const done = !!doneMap[k];
    if (done) total += w;
    document.getElementById('rs-' + k)?.classList.toggle('done', done);
  });
  document.getElementById('r-pct').textContent = total + '%';
  document.getElementById('r-fill').style.width = total + '%';
}

function switchStudio(s){
  activeStudio = s;
  toggleSidebar(false);
  updateSectionHero(s);
  document.querySelectorAll('.nav-item').forEach(b => b.classList.toggle('active', b.dataset.s === s));
  document.querySelectorAll('.pane').forEach(p => p.classList.remove('active'));
  document.getElementById('pane-' + s).classList.add('active');

  const isFull = ['hist','crm','rbac','msgs'].includes(s);
  document.getElementById('input-card').style.display = isFull ? 'none' : '';
  document.getElementById('workspace-grid').style.gridTemplateColumns = isFull ? '1fr' : '';

  if (!isFull) {
    document.getElementById('panel-title').textContent = STUDIO_META[s][uiLang];
    document.getElementById('btn-run').textContent = STUDIO_META[s].btn;
    document.getElementById('f-jd').style.display = (s==='ats' || s==='cl' || s==='iv') ? 'block' : 'none';
    document.getElementById('f-company').style.display = (s==='cl') ? 'grid' : 'none';
    document.getElementById('f-jobs').style.display = (s==='jobs') ? 'grid' : 'none';
    document.getElementById('f-fullname').style.display = (s==='pf') ? 'block' : 'none';
  } else if (s === 'hist') {
    loadHistory();
  } else if (s === 'crm') {
    loadCRM();
  } else if (s === 'rbac') {
    loadRBAC();
  } else if (s === 'msgs') {
    loadMessages();
  }
}

function applyCVTheme(){
  const t = document.getElementById('cv-theme').value;
  document.getElementById('cv-sheet').classList.toggle('theme-modern', t === 'modern');
}
function setStatus(msg, kind=''){
  const el = document.getElementById('status-box');
  el.textContent = msg;
  el.className = 'alert show' + (kind ? ' ' + kind : '');
}
function setStepper(step){
  const box = document.getElementById('stepper');
  if (step === 0) { box.classList.remove('show'); return; }
  box.classList.add('show');
  for (let i=1;i<=4;i++){
    const row = document.getElementById('st-'+i);
    const ico = document.getElementById('st-'+i+'-i');
    row.classList.remove('active','done');
    if (i < step) { row.classList.add('done'); ico.textContent = '✓'; }
    else if (i === step) { row.classList.add('active'); ico.innerHTML = '<span class="spin"></span>'; }
    else { ico.textContent = '•'; }
  }
}
function authHeaders(){
  const h = { 'Content-Type':'application/json' };
  if (authToken) h['Authorization'] = 'Bearer ' + authToken;
  return h;
}
function esc(s){
  return String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
async function copyText(id){
  await navigator.clipboard.writeText(document.getElementById(id).value || '');
  toast('تم النسخ إلى الحافظة ✅');
}

// Drag & Drop handlers
const dz = document.getElementById('dropzone');
['dragenter','dragover'].forEach(ev => dz.addEventListener(ev, e => { e.preventDefault(); dz.classList.add('drag'); }));
['dragleave','drop'].forEach(ev => dz.addEventListener(ev, e => { e.preventDefault(); dz.classList.remove('drag'); }));
dz.addEventListener('drop', e => { if (e.dataTransfer?.files?.[0]) handleFile(e.dataTransfer.files[0]); });

async function init(){
  const savedTheme = localStorage.getItem('hp_cf_theme') || 'dark';
  setTheme(savedTheme);
  const savedModel = localStorage.getItem('hp_cf_model');
  if (savedModel) {
    document.getElementById('ai-model').value = savedModel;
    document.getElementById('modal-ai-model').value = savedModel;
  }
  renderReadiness();
  updateSectionHero('cv');
  setInputMode('survey');
  try {
    const h = await (await fetch('/api/health')).json();
    const ok = h.database === 'd1-connected';
    document.getElementById('db-dot').className = ok ? 'dot' : 'dot warn';
  } catch { document.getElementById('db-dot').className = 'dot warn'; }
  try {
    const d = await (await fetch('/api/ai/status')).json();
    document.getElementById('ai-dot').className = d.configured ? 'dot' : 'dot warn';
    document.getElementById('ai-status-lbl').textContent = d.configured ? 'Gemini AI متصل' : 'مفتاح Gemini مفقود';
    document.getElementById('ai-keys-lbl').textContent = d.configured ? (d.keys_count + ' Keys') : 'Setup';
  } catch {}
  if (authToken) {
    const r = await fetch('/api/auth/verify', { method:'POST', headers:authHeaders() });
    if (r.ok) { const d = await r.json(); setUser(d.user); loadHistory(); }
    else { authToken=''; localStorage.removeItem('hp_cf_token'); }
  }
}
function setUser(u){
  currentUser = u;
  const rb = document.getElementById('user-role-btn');
  const pw = document.getElementById('btn-pw');
  const adminNav = document.getElementById('admin-nav-section');
  const aiBtn = document.getElementById('btn-ai-settings');
  const aiModelWrap = document.getElementById('ai-model-wrap');
  if (u) {
    const isAdmin = u.role_id === 'admin';
    const permsCount = Array.isArray(u.permissions) ? u.permissions.length : (isAdmin ? 7 : 2);
    rb.style.display = 'inline-flex';
    rb.innerHTML = '<span>🛡️</span><span style="display:flex;flex-direction:column;align-items:flex-start"><strong style="font-size:11.5px;color:#fff">' + esc(u.full_name || u.email) + '</strong><small style="font-size:9.5px;color:#c7d2fe;font-weight:600">' + (isAdmin ? 'مدير النظام (كامل الصلاحيات)' : esc(u.plan_name || u.role_id)) + '</small></span>';
    pw.style.display = '';
    if (adminNav) adminNav.style.display = isAdmin ? 'flex' : 'none';
    if (aiBtn) aiBtn.style.display = isAdmin ? 'inline-flex' : 'none';
    if (aiModelWrap) aiModelWrap.style.display = isAdmin ? 'block' : 'none';
    document.getElementById('role-chip').textContent = 'الدور: ' + (isAdmin ? 'مدير النظام (كامل الصلاحيات)' : (u.plan_name || u.role_id)) + ' • ' + permsCount + ' صلاحيات';
  } else {
    rb.style.display = 'none';
    pw.style.display = 'none';
    if (adminNav) adminNav.style.display = 'none';
    if (aiBtn) aiBtn.style.display = 'none';
    if (aiModelWrap) aiModelWrap.style.display = 'none';
    document.getElementById('role-chip').textContent = 'الوضع المجاني • Edge Runtime';
  }
  document.getElementById('btn-auth').style.display = u ? 'none' : '';
  document.getElementById('btn-logout').style.display = u ? '' : 'none';
}
function openAuth(){ document.getElementById('auth-modal').classList.add('show'); document.getElementById('auth-err').className='alert err'; }
function closeAuth(){ document.getElementById('auth-modal').classList.remove('show'); }
function setAuthMode(m){
  authMode = m;
  document.getElementById('tab-login').classList.toggle('active', m==='login');
  document.getElementById('tab-reg').classList.toggle('active', m==='register');
  document.getElementById('reg-name-wrap').style.display = m==='register' ? '' : 'none';
  document.getElementById('auth-title').textContent = m==='login' ? 'تسجيل الدخول' : 'إنشاء حساب جديد';
}
async function submitAuth(){
  const errEl = document.getElementById('auth-err'); errEl.className='alert err';
  const r = await fetch(authMode==='login'?'/api/auth/login':'/api/auth/register', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({
      email: document.getElementById('auth-email').value.trim(),
      password: document.getElementById('auth-pass').value,
      full_name: document.getElementById('auth-name').value.trim(),
    })
  });
  const d = await r.json().catch(()=>({}));
  if(!r.ok){ errEl.textContent=d.detail||'فشلت العملية'; errEl.className='alert err show'; return; }
  authToken = d.token || ''; if(authToken) localStorage.setItem('hp_cf_token', authToken);
  setUser(d.user); closeAuth(); loadHistory();
  toast('تم تسجيل الدخول بنجاح ✅');
}
async function logout(){
  try {
    await fetch('/api/auth/logout', { method:'POST', headers:authHeaders(), credentials:'include' });
  } catch {}
  authToken = '';
  localStorage.removeItem('hp_cf_token');
  setUser(null);
  toast('تم تسجيل الخروج بنجاح...');
  window.location.href = '/login';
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
      const MIN_NATIVE_CHARS = 40;
      const pageMap = {};
      const scannedNums = [];
      for(let i=1;i<=pdf.numPages;i++){
        const page = await pdf.getPage(i);
        const c = await page.getTextContent();
        const pt = c.items.map(it=>it.str).join(' ').trim();
        if(pt.length >= MIN_NATIVE_CHARS){
          pageMap[i] = pt;
        } else {
          pageMap[i] = pt;
          scannedNums.push(i);
        }
      }
      if(scannedNums.length > 0){
        const maxOcr = Math.min(scannedNums.length, 10);
        for(let k=0;k<maxOcr;k++){
          const pNum = scannedNums[k];
          setStatus('تم اكتشاف صفحة مصوّرة ('+pNum+'/'+pdf.numPages+') — جارٍ القراءة عبر Gemini Vision OCR ('+(k+1)+'/'+maxOcr+')...');
          try{
            const page = await pdf.getPage(pNum);
            const vp = page.getViewport({ scale: 1.9 });
            const canvas = document.createElement('canvas');
            canvas.width = Math.round(vp.width);
            canvas.height = Math.round(vp.height);
            const ctx = canvas.getContext('2d');
            await page.render({ canvasContext: ctx, viewport: vp }).promise;
            const dataUrl = canvas.toDataURL('image/jpeg', 0.82);
            const r = await fetch('/api/ocr-pdf-pages', {
              method: 'POST',
              headers: authHeaders(),
              body: JSON.stringify({ pages: [{ pageNumber: pNum, imageBase64: dataUrl, mimeType: 'image/jpeg' }] }),
            });
            if(r.ok){
              const data = await r.json();
              const ocrText = (data.results && data.results[0] && data.results[0].text) ? data.results[0].text.trim() : '';
              if(ocrText.length > (pageMap[pNum] || '').length){
                pageMap[pNum] = '[OCR]\\n' + ocrText;
              }
            }
          } catch(ocrErr){
            console.warn('OCR failed for page', pNum, ocrErr);
          }
        }
      }
      const ordered = [];
      for(let i=1;i<=pdf.numPages;i++){
        if(pageMap[i] && pageMap[i].trim()){
          ordered.push('--- [Page '+i+'] ---\\n' + pageMap[i].trim());
        }
      }
      text = ordered.join('\\n\\n');
    } else throw new Error('صيغة غير مدعومة — استخدم PDF أو DOCX أو TXT.');
    text = text.trim();
    if(!text) throw new Error('لم يُعثر على نص (قد يكون الملف صورة ممسوحة ضوئياً).');
    document.getElementById('raw-text').value = text;
    updateCharCount();
    setStatus('تم استخراج ' + text.length.toLocaleString() + ' حرف بنجاح داخل متصفحك ✅', 'ok');
    toast('تم تحميل بيانات السيرة الذاتية ✅');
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
  document.getElementById('status-box').className = 'alert';
  setStepper(1);
  const t1 = setTimeout(()=>setStepper(2), 350);
  const t2 = setTimeout(()=>setStepper(3), 2600);

  try {
    let url = '', body = {};
    if(activeStudio==='cv'){ url='/api/cv/generate'; body={ raw_text, target_role, language, model }; }
    else if(activeStudio==='ats'){ url='/api/ats/analyze'; body={ cv_text:raw_text, jd_text, language, model }; }
    else if(activeStudio==='cl'){ url='/api/cover-letter/generate'; body={ cv_text:raw_text, jd_text, target_role, company:document.getElementById('company-name').value.trim(), tone:document.getElementById('cl-tone').value, language, model }; }
    else if(activeStudio==='li'){ url='/api/linkedin/optimize'; body={ cv_text:raw_text, target_role, language, model }; }
    else if(activeStudio==='jobs'){ url='/api/jobs/match'; body={ cv_text:raw_text, target_role, location:document.getElementById('job-loc').value.trim(), work_mode:document.getElementById('job-mode').value, language, model }; }
    else if(activeStudio==='iv'){ url='/api/interview/prep'; body={ cv_text:raw_text, target_role, jd_text, language, model }; }
    else if(activeStudio==='pf'){ url='/api/portfolio/generate'; body={ cv_text:raw_text, full_name:document.getElementById('pf-name').value.trim()||target_role, language, model }; }

    const r = await fetch(url, { method:'POST', headers:authHeaders(), body:JSON.stringify(body) });
    const d = await r.json().catch(()=>({}));
    if(!r.ok) throw new Error(d.detail || ('HTTP ' + r.status));

    clearTimeout(t1); clearTimeout(t2);
    setStepper(4);
    if(activeStudio==='cv') renderCV(d.cv, language);
    else if(activeStudio==='ats') renderATS(d.ats);
    else if(activeStudio==='cl') renderCL(d.cover_letter);
    else if(activeStudio==='li') renderLI(d.linkedin);
    else if(activeStudio==='jobs') renderJobs(d.jobs);
    else if(activeStudio==='iv') renderIV(d.interview);
    else if(activeStudio==='pf') renderPF(d);

    markDone(activeStudio);
    setTimeout(()=>setStepper(0), 900);
    setStatus('✅ اكتملت العملية بنجاح باستخدام ' + (d.modelUsed||'Gemini') + (d.saved_output_id?' وحُفظت في D1!':'!'), 'ok');
    toast('تم التوليد بنجاح ✅');
    if(currentUser) loadHistory();
  } catch(e){
    clearTimeout(t1); clearTimeout(t2); setStepper(0);
    setStatus('خطأ: ' + (e.message||'فشلت العملية'), 'err');
  } finally { btn.disabled = false; }
}

function printCvSheet(){
  const sheet = document.getElementById('cv-sheet');
  if(!sheet) return;
  const dir = sheet.dir || 'rtl';
  const isModern = sheet.classList.contains('theme-modern');
  const titleText = (currentCV && currentCV.full_name) ? ('CV - ' + currentCV.full_name) : 'HirePath AI CV';
  const iframe = document.createElement('iframe');
  iframe.style.cssText = 'position:fixed;right:0;bottom:0;width:0;height:0;border:0;visibility:hidden';
  document.body.appendChild(iframe);
  const doc = iframe.contentWindow.document;
  doc.open();
  doc.write('<!DOCTYPE html><html lang="'+(dir==='rtl'?'ar':'en')+'" dir="'+dir+'"><head><meta charset="utf-8"><title>'+esc(titleText)+'</title>'+
    '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'+
    '<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">'+
    '<style>'+
      '@page{size:A4;margin:9mm 12mm}'+
      '*{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}'+
      'body{margin:0;padding:0;background:#fff;color:#0f172a;font-family:"Cairo","Inter",sans-serif;font-size:11.6px;line-height:1.42}'+
      '.cv-sheet{width:100%}'+
      '.cv-hero{text-align:center;border-bottom:2.2px solid #0f2942;padding-bottom:8px;margin-bottom:10px}'+
      'h1{margin:0;font-size:21px;font-weight:900;color:#0f172a}'+
      '.headline{font-weight:800;font-size:11.6px;color:#1e40af;margin:2px 0 4px}'+
      '.contact{font-size:9.9px;color:#475569;margin:0;display:block;text-align:center}'+
      '.sec{margin-bottom:9px;page-break-inside:avoid;break-inside:avoid}'+
      '.sec-title{font-size:11px;font-weight:900;color:#0f2942;border-bottom:1.2px solid #cbd5e1;padding-bottom:2px;margin:0 0 5px}'+
      '.sec p{margin:0;font-size:10.4px;color:#334155;text-align:justify}'+
      '.skills{display:grid;grid-template-columns:1fr 1fr;gap:3px 16px}'+
      '.skill{font-size:10.2px;color:#334155;font-weight:600;display:flex;align-items:flex-start;gap:5px}'+
      '.skill::before{content:"▪";color:#2563eb;font-size:9px;line-height:1.45;flex-shrink:0}'+
      '.exp{margin-bottom:6px}'+
      '.exp-head{display:flex;justify-content:space-between;align-items:baseline;gap:10px;font-weight:800;color:#0f172a;font-size:10.8px}'+
      '.exp-date{color:#1e40af;font-size:9.8px;font-weight:700;white-space:nowrap}'+
      '.exp-sub{color:#475569;font-size:10px;font-weight:600;margin:1px 0 2px;display:flex;justify-content:space-between}'+
      'ul{margin:2px 0 0;padding:0;list-style:none}'+
      'li{margin:1.5px 0;color:#334155;font-size:10.2px;position:relative;padding-inline-start:11px;text-align:justify}'+
      'li::before{content:"▪";color:#2563eb;position:absolute;inset-inline-start:0;top:0;font-size:8.5px}'+
      (isModern?'.cv-hero{background:#0f2942;color:#fff;padding:18px 22px;border-radius:6px;border-bottom:none}.cv-hero h1{color:#fff}.cv-hero .headline{color:#7dd3fc}.cv-hero .contact{color:#cbd5e1}.sec-title{border-bottom:2px solid #0ea5e9}':'')+
    '</style></head><body><div class="cv-sheet">'+sheet.innerHTML+'</div></body></html>');
  doc.close();
  const win = iframe.contentWindow;
  setTimeout(()=>{
    try { win.focus(); win.print(); } finally {
      setTimeout(()=>{ try { document.body.removeChild(iframe); } catch {} }, 1500);
    }
  }, 600);
}

function renderCV(cv, lang){
  currentCV = cv;
  const isAr = lang==='ar' || (lang!=='en' && /[\\u0600-\\u06FF]/.test((cv.full_name||'')+' '+(cv.summary||'')));
  const sheet = document.getElementById('cv-sheet'); sheet.dir = isAr?'rtl':'ltr';
  const L = isAr ? {s:'الملخص المهني والتنفيذي',k:'الكفاءات الأساسية والخبرات التقنية',e:'الخبرات المهنية',d:'المؤهلات الأكاديمية',c:'الشهادات المهنية والدورات المعتمدة',l:'اللغات',t:'💡 توصيات رفع نقاط ATS:'}
                 : {s:'Executive Summary',k:'Core Competencies & Technical Proficiency',e:'Professional Experience',d:'Education & Academic Qualifications',c:'Professional Certifications',l:'Languages',t:'💡 ATS Optimization Tips:'};
  const contacts = [cv.location,cv.phone,cv.email,cv.linkedin].filter(Boolean).map(esc);
  sheet.innerHTML =
    '<div class="cv-hero"><h1>'+esc(cv.full_name||'Candidate')+'</h1><div class="headline">'+esc(cv.headline||'')+'</div>'+
    (contacts.length?'<div class="contact">'+contacts.join('  •  ')+'</div>':'')+'</div>'+
    (cv.summary?'<div class="sec"><h4 class="sec-title">'+L.s+'</h4><p style="margin:0;text-align:justify;color:#334155">'+esc(cv.summary)+'</p></div>':'')+
    ((cv.core_skills||[]).length?'<div class="sec"><h4 class="sec-title">'+L.k+'</h4><div class="skills">'+cv.core_skills.map(x=>'<span class="skill">'+esc(x)+'</span>').join('')+'</div></div>':'')+
    ((cv.experience||[]).length?'<div class="sec"><h4 class="sec-title">'+L.e+'</h4>'+cv.experience.map(ex=>'<div class="exp"><div class="exp-head"><span>'+esc(ex.role)+'</span><span class="exp-date">'+esc(ex.period||'')+'</span></div><div class="exp-sub"><span>'+esc(ex.company||'')+'</span><span>'+esc(ex.location||'')+'</span></div><ul>'+(ex.achievements||[]).map(a=>'<li>'+esc(a)+'</li>').join('')+'</ul></div>').join('')+'</div>':'')+
    ((cv.education||[]).length?'<div class="sec"><h4 class="sec-title">'+L.d+'</h4>'+cv.education.map(ed=>'<div class="exp"><div class="exp-head"><span>'+esc(ed.degree)+'</span><span class="exp-date">'+esc(ed.year||'')+'</span></div><div class="exp-sub"><span>'+esc(ed.institution||'')+'</span><span></span></div></div>').join('')+'</div>':'')+
    ((cv.certifications||[]).length?'<div class="sec"><h4 class="sec-title">'+L.c+'</h4><ul>'+cv.certifications.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul></div>':'')+
    ((cv.languages||[]).length?'<div class="sec"><h4 class="sec-title">'+L.l+'</h4><p style="margin:0;color:#334155;font-weight:600">'+cv.languages.map(esc).join('   •   ')+'</p></div>':'');
  applyCVTheme();
  const sp = document.getElementById('score-pill'); sp.style.display=''; sp.textContent='ATS Score: '+(cv.ats_score||85)+'%';
  const tb = document.getElementById('tips-box');
  if((cv.ats_tips||[]).length){ tb.style.display=''; tb.innerHTML='<h4>'+L.t+'</h4><ul style="margin:0;padding-inline-start:18px;font-size:12.5px">'+cv.ats_tips.map(t=>'<li>'+esc(t)+'</li>').join('')+'</ul>'; } else tb.style.display='none';
  document.getElementById('btn-pdf').disabled=false; document.getElementById('btn-word').disabled=false;
}

function renderATS(a){
  const score = Math.max(0, Math.min(100, Number(a.match_score||0)));
  const r = 42, circ = 2*Math.PI*r, off = circ - (score/100)*circ;
  const sec = a.section_scores || {};
  const bars = [['تطابق المهارات',sec.skills_match],['ملاءمة الخبرات',sec.experience_relevance],['تنسيق ATS',sec.ats_formatting],['الأرقام والإنجازات',sec.impact_metrics]];
  document.getElementById('ats-result').innerHTML =
    '<div class="subbox" style="display:flex;align-items:center;gap:18px;flex-wrap:wrap">'+
      '<svg width="106" height="106" viewBox="0 0 106 106" style="flex-shrink:0"><circle cx="53" cy="53" r="'+r+'" fill="none" stroke="rgba(148,163,184,.2)" stroke-width="10"/><circle cx="53" cy="53" r="'+r+'" fill="none" stroke="#10b981" stroke-width="10" stroke-linecap="round" stroke-dasharray="'+circ+'" stroke-dashoffset="'+off+'" transform="rotate(-90 53 53)"/><text x="53" y="59" text-anchor="middle" fill="currentColor" font-size="21" font-weight="800" font-family="Inter,sans-serif">'+score+'%</text></svg>'+
      '<div style="flex:1;min-width:200px"><strong style="font-size:16px">'+esc(a.verdict||'')+'</strong><p style="margin:6px 0 0;font-size:13px;color:var(--text-soft);line-height:1.6">'+esc(a.summary||'')+'</p></div>'+
    '</div>'+
    '<div class="subbox"><h4>تقييم الأقسام التفصيلي</h4>'+bars.map(([k,v])=>'<div style="margin-bottom:9px;font-size:12.5px"><div style="display:flex;justify-content:space-between"><span>'+k+'</span><strong>'+esc(v??0)+'%</strong></div><div class="bar-track"><div class="bar-fill" style="width:'+Math.min(100,Number(v||0))+'%"></div></div></div>').join('')+'</div>'+
    '<div class="subbox"><h4>الكلمات المفتاحية المتطابقة ✅</h4>'+(a.matched_keywords||[]).map(k=>'<span class="chip chip-ok">'+esc(k)+'</span>').join('')+'</div>'+
    '<div class="subbox"><h4>الكلمات الناقصة المطلوب إضافتها ⚠️</h4>'+(a.missing_keywords||[]).map(k=>'<span class="chip chip-miss">'+esc(k)+'</span>').join('')+'</div>'+
    '<div class="subbox"><h4>خطة التحسين الفورية للوصول إلى 100%</h4><ul style="margin:0;padding-inline-start:18px;font-size:13px;line-height:1.7">'+(a.action_plan||[]).map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul></div>';
}

function renderCL(cl){
  const full = [cl.subject ? 'Subject: '+cl.subject : '', '', cl.greeting||'', '', ...(cl.body_paragraphs||[]), '', cl.sign_off||''].join('\\n');
  document.getElementById('cl-copy-src').value = full;
  document.getElementById('btn-copy-cl').disabled = false;
  document.getElementById('cl-result').innerHTML =
    '<div class="subbox"><h4>'+esc(cl.subject||'خطاب التقديم')+'</h4><p style="font-weight:700">'+esc(cl.greeting||'')+'</p>'+(cl.body_paragraphs||[]).map(p=>'<p style="line-height:1.75;font-size:13.5px">'+esc(p)+'</p>').join('')+'<p style="white-space:pre-line;font-weight:700;margin-top:16px">'+esc(cl.sign_off||'')+'</p></div>'+
    ((cl.key_highlights||[]).length?'<div class="subbox"><h4>أبرز نقاط القوة</h4><ul style="margin:0;padding-inline-start:18px;font-size:13px">'+cl.key_highlights.map(h=>'<li>'+esc(h)+'</li>').join('')+'</ul></div>':'');
}

function renderLI(li){
  document.getElementById('li-copy-src').value = li.about_section || '';
  document.getElementById('btn-copy-li').disabled = false;
  document.getElementById('li-result').innerHTML =
    '<div class="subbox" style="display:flex;align-items:center;justify-content:space-between"><h4 style="margin:0">درجة تحسين محركات البحث (Recruiter SEO)</h4><span class="pill-score">'+esc(li.seo_score??85)+'%</span></div>'+
    '<div class="subbox"><h4>3 خيارات للعنوان المهني (Headline)</h4><ul style="margin:0;padding-inline-start:18px;font-size:13px;line-height:1.7">'+(li.headlines||[]).map(h=>'<li>'+esc(h)+'</li>').join('')+'</ul></div>'+
    '<div class="subbox"><h4>قسم نبذة عني (About) جاهز للنسخ</h4><p style="white-space:pre-line;line-height:1.75;margin:0;font-size:13px">'+esc(li.about_section||'')+'</p></div>'+
    '<div class="subbox"><h4>أهم المهارات المقترحة</h4>'+(li.top_skills||[]).map(s=>'<span class="chip chip-blue">'+esc(s)+'</span>').join('')+'</div>'+
    '<div class="subbox"><h4>صياغات محسّنة للخبرات</h4><ul style="margin:0;padding-inline-start:18px;font-size:13px;line-height:1.7">'+(li.experience_upgrades||[]).map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul></div>';
}

function renderJobs(j){
  document.getElementById('jobs-result').innerHTML =
    '<div class="subbox"><strong>المستوى المهني المستخلص: <span style="color:#38bdf8">'+esc(j.candidate_level||'')+'</span></strong><p style="margin:6px 0 0;font-size:13px;color:var(--text-soft)">'+esc(j.summary||'')+'</p></div>'+
    (j.matched_roles||[]).map(r => {
      const q = encodeURIComponent(r.search_query || r.title || '');
      return '<div class="job-card"><div class="job-head"><strong style="font-size:14.5px">'+esc(r.title)+'</strong><span class="pill-score">'+esc(r.match_percent??85)+'% تطابق</span></div>'+
        '<p style="margin:6px 0;font-size:12.5px;color:var(--text-soft)">'+esc(r.why_fit||'')+'</p>'+
        (r.salary_band?'<div style="font-size:12px;color:#fbbf24;margin-bottom:6px">💰 النطاق التقديري: '+esc(r.salary_band)+'</div>':'')+
        '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:8px">'+
          '<a class="btn btn-sm btn-primary" href="https://www.linkedin.com/jobs/search/?keywords='+q+'" target="_blank">بحث LinkedIn ↗</a>'+
          '<a class="btn btn-sm" href="https://wuzzuf.net/search/jobs/?q='+q+'" target="_blank">بحث Wuzzuf ↗</a>'+
        '</div></div>';
    }).join('') +
    ((j.skill_gaps||[]).length?'<div class="subbox"><h4>مهارات إضافية تعزز فرصك</h4>'+j.skill_gaps.map(s=>'<span class="chip chip-blue">'+esc(s)+'</span>').join('')+'</div>':'');
}

function renderIV(iv){
  document.getElementById('iv-result').innerHTML =
    (iv.elevator_pitch?'<div class="subbox"><h4>🎙️ عرض التعريف بنفسك (60 ثانية)</h4><p style="margin:0;line-height:1.75;font-size:13px">'+esc(iv.elevator_pitch)+'</p></div>':'')+
    '<div class="subbox"><h4>أسئلة الموارد البشرية (HR)</h4>'+(iv.hr_questions||[]).map(q=>'<details class="qa-card"><summary>'+esc(q.question)+'</summary><p style="font-size:11.5px;color:var(--muted);margin:8px 0 4px">يختبر: '+esc(q.what_they_test||'')+'</p><p style="font-size:13px;line-height:1.7;margin:0">'+esc(q.model_answer||'')+'</p></details>').join('')+'</div>'+
    '<div class="subbox"><h4>أسئلة فنية (Technical)</h4>'+(iv.technical_questions||[]).map(q=>'<details class="qa-card"><summary>'+esc(q.question)+'</summary><p style="font-size:13px;line-height:1.7;margin:8px 0 0">'+esc(q.model_answer||'')+'</p></details>').join('')+'</div>'+
    ((iv.questions_to_ask||[]).length?'<div class="subbox"><h4>أسئلة ذكية تطرحها على المحاوِر</h4><ul style="margin:0;padding-inline-start:18px;font-size:13px;line-height:1.7">'+iv.questions_to_ask.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul></div>':'');
}

function renderPF(d){
  document.getElementById('pf-result').innerHTML =
    '<div class="subbox" style="text-align:center;padding:26px"><div style="font-size:40px;margin-bottom:8px">🚀</div><h3 style="margin:0 0 8px;color:#34d399">موقع البورتفوليو الشخصي حي الآن!</h3><p style="margin:0 0 14px;direction:ltr"><code style="background:var(--input);padding:5px 10px;border-radius:8px;border:1px solid var(--border)">'+esc(d.url)+'</code></p><div style="display:flex;justify-content:center;gap:10px;flex-wrap:wrap"><a class="btn btn-primary" href="'+esc(d.url)+'" target="_blank">🌐 فتح الموقع الحي</a><button class="btn" onclick="navigator.clipboard.writeText(\\''+esc(d.url)+'\\');toast(\\'تم نسخ رابط البورتفوليو ✅\\')">📋 نسخ الرابط</button></div></div>'+
    '<iframe src="'+esc(d.url)+'" style="width:100%;height:560px;border:1px solid var(--border);border-radius:14px;background:#071022"></iframe>';
}

async function loadHistory(){
  const list = document.getElementById('history-list');
  if(!currentUser){ list.innerHTML='<div class="subbox"><small style="color:var(--muted)">سجّل الدخول لعرض مخرجاتك المحفوظة في Neon Postgres.</small></div>'; return; }
  const r = await fetch('/api/user/outputs', { headers:authHeaders() });
  if(!r.ok) return;
  const d = await r.json();
  if(!d.outputs || !d.outputs.length){ list.innerHTML='<div class="subbox"><small style="color:var(--muted)">لا توجد مخرجات محفوظة بعد.</small></div>'; return; }
  list.innerHTML = d.outputs.map(o =>
    '<div class="h-row"><div><strong>'+esc(o.title)+'</strong><div style="font-size:11.5px;color:var(--muted);margin-top:2px">'+esc(o.service_type)+' • '+esc((o.created_at||'').slice(0,16).replace('T',' '))+'</div></div><div class="topbar-group"><button class="btn btn-sm" onclick="openOutput('+o.id+')">فتح</button><button class="btn btn-danger btn-sm" onclick="delOutput('+o.id+')">حذف</button></div></div>'
  ).join('');
}
async function openOutput(id){
  const r = await fetch('/api/user/outputs/'+id, { headers:authHeaders() });
  if(!r.ok) return;
  const d = await r.json();
  if(!d.payload) return;
  if(d.service_type==='cv'){ switchStudio('cv'); renderCV(d.payload, document.getElementById('cv-lang').value); }
  else if(d.service_type==='ats'){ switchStudio('ats'); renderATS(d.payload); }
  else if(d.service_type==='cover_letter'){ switchStudio('cl'); renderCL(d.payload); }
  else if(d.service_type==='linkedin'){ switchStudio('li'); renderLI(d.payload); }
  else if(d.service_type==='jobs'){ switchStudio('jobs'); renderJobs(d.payload); }
  else if(d.service_type==='interview'){ switchStudio('iv'); renderIV(d.payload); }
  toast('تم استرجاع الملف من D1 ✅');
}
async function delOutput(id){
  await fetch('/api/user/outputs/'+id, { method:'DELETE', headers:authHeaders() });
  loadHistory(); toast('تم الحذف');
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

let crmRows = [];
const ALL_PERMS_META = [
  ['create_cv','إنشاء وتوليد السير الذاتية'],
  ['ats_audit','محلل التوافق وسحابة الكلمات'],
  ['cover_letter','استوديو خطابات التقديم'],
  ['export_pdf','تصدير Word و PDF (صفحة/صفحتان)'],
  ['view_subscribers','إدارة المشتركين والعملاء (CRM)'],
  ['manage_roles','إدارة الصلاحيات والأدوار'],
  ['manage_settings','إعدادات الذكاء الاصطناعي والنظام'],
];

async function loadCRM(){
  try {
    const [stR, subR, msgR] = await Promise.all([
      fetch('/api/admin/stats', { headers:authHeaders() }),
      fetch('/api/subscribers', { headers:authHeaders() }),
      fetch('/api/admin/messages', { headers:authHeaders() }),
    ]);
    if (stR.ok) {
      const s = await stR.json();
      document.getElementById('crm-kpis').innerHTML = [
        ['إجمالي المستخدمين', s.total_users, '#38bdf8'],
        ['مشتركين PRO', s.pro_users, '#10b981'],
        ['المخرجات المحفوظة', s.total_outputs, '#a855f7'],
        ['مواقع البورتفوليو', s.total_portfolios, '#f59e0b'],
        ['رسائل التواصل', s.total_messages, '#3b82f6'],
      ].map(([l,v,c]) => '<div class="kpi-card" style="--kpi-color:'+c+'"><div class="kpi-val">'+v+'</div><div class="kpi-lbl">'+l+'</div></div>').join('');
    }
    if (msgR.ok) {
      const md = await msgR.json();
      const ml = md.messages || [];
      document.getElementById('crm-msgs-preview').innerHTML = ml.length
        ? ml.slice(0,3).map(m => '<div class="log-row" style="text-align:start"><div><strong style="color:#fff">'+esc(m.subject)+'</strong><div style="font-size:11.5px;color:#38bdf8">'+esc(m.name)+' • '+esc(m.email)+'</div></div><small style="color:var(--muted)">'+esc((m.created_at||'').slice(0,10))+'</small></div>').join('')
        : 'لا توجد رسائل عملاء واردة حالياً';
    }
    if (subR.ok) {
      const d = await subR.json();
      crmRows = d.subscribers || [];
      renderCRMTable();
    }
  } catch { toast('تعذر تحميل بيانات المشتركين'); }
}

function renderCRMTable(){
  const q = (document.getElementById('crm-search')?.value || '').toLowerCase();
  const rows = crmRows.filter(u => !q || (u.full_name+' '+u.email+' '+u.username).toLowerCase().includes(q));
  document.getElementById('crm-cards').innerHTML = rows.map(u => {
    const initial = esc((u.full_name || u.email || 'U').trim().charAt(0).toUpperCase());
    const roleLabel = u.role_id==='admin' ? 'مدير النظام' : (u.role_id==='pro' ? 'مشترك احترافي (PRO)' : 'مشترك أساسي (Basic)');
    const roleCls = u.role_id==='admin' ? 'pr-admin' : (u.role_id==='pro' ? 'pr-pro' : 'pr-basic');
    const avCls = u.role_id==='admin' ? ' admin' : (u.role_id==='pro' ? ' pro' : '');
    const stText = u.subscription_status==='active' ? 'نشط' : esc(u.subscription_status||'pending');
    return '<div class="crm-row">'+
      '<div class="sub-ident"><div class="sub-avatar'+avCls+'" style="width:38px;height:38px;font-size:15px">'+initial+'</div><div style="min-width:0"><strong style="display:block;font-size:13.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">'+esc(u.full_name)+'</strong><small style="color:var(--muted);font-size:11px">'+esc(u.email)+'</small></div></div>'+
      '<div><span class="q-pill" style="display:inline-block">'+roleLabel+'</span></div>'+
      '<div><span class="pill-role '+roleCls+'">'+esc(u.plan_name||u.role_id)+'</span></div>'+
      '<div><span class="pill-role pr-pro">'+stText+'</span></div>'+
      '<div style="font-family:var(--font-en);font-weight:800;font-size:12px;text-align:center"><span style="color:#60a5fa">'+(u.cvs_generated||0)+'</span> / <span style="color:#c084fc">'+(u.ats_audits||0)+'</span> / <span style="color:#34d399">'+(u.cover_letters_generated||0)+'</span></div>'+
      '<div style="font-family:var(--font-en);font-size:11.5px;color:var(--muted);text-align:center">'+esc(u.subscription_expiry||'—')+'</div>'+
      '<button class="crm-detail-btn" onclick="openSubscriberDetail('+u.id+')">عرض الملف التفصيلي</button>'+
    '</div>';
  }).join('') || '<div style="padding:26px;text-align:center;color:var(--muted)">لا توجد نتائج مطابقة للبحث</div>';
}

let activeSubId = null;
async function openSubscriberDetail(id){
  activeSubId = id;
  openModal('sub-detail-modal');
  const body = document.getElementById('sub-detail-body');
  body.innerHTML = '<div style="text-align:center;padding:40px;color:var(--muted)">⏳ جارٍ تحميل ملف المشترك...</div>';
  const r = await fetch('/api/subscribers/' + id, { headers:authHeaders() });
  if (!r.ok) { body.innerHTML = '<div class="alert err show">تعذر تحميل البيانات</div>'; return; }
  const d = await r.json();
  const u = d.subscriber;
  const logs = d.activity_logs || [];
  const outs = d.outputs || [];
  const initial = esc((u.full_name || u.email || 'U').trim().charAt(0).toUpperCase());
  const effPerms = u.permissions || [];

  body.innerHTML =
    '<div style="display:flex;align-items:center;gap:14px;flex-wrap:wrap;padding-bottom:14px;border-bottom:1px solid var(--border)">'+
      '<div class="sub-avatar pro" style="width:52px;height:52px;font-size:22px">'+initial+'</div>'+
      '<div style="flex:1"><div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap"><strong style="font-size:20px">'+esc(u.full_name)+'</strong><span class="pill-role pr-pro">'+esc(u.subscription_status||'active')+'</span><span class="pill-role pr-admin">'+esc(u.plan_name||u.role_id)+'</span></div><div style="font-size:12.5px;color:var(--muted);margin-top:2px">'+esc(u.email)+' • @'+esc(u.username)+'</div></div>'+
    '</div>'+

    '<div class="dt-grid2">'+
      '<div class="dt-card">'+
        '<h4><span>📊 إحصائيات الاستخدام</span></h4>'+
        '<div class="stat-3">'+
          '<div class="stat-tile"><strong style="color:#60a5fa">'+(u.cvs_generated||0)+'</strong><small>سير ذاتية</small></div>'+
          '<div class="stat-tile"><strong style="color:#c084fc">'+(u.ats_audits||0)+'</strong><small>فحص ATS</small></div>'+
          '<div class="stat-tile"><strong style="color:#34d399">'+(u.cover_letters_generated||0)+'</strong><small>خطابات</small></div>'+
        '</div>'+
        '<div style="display:flex;justify-content:space-between;font-size:12.5px;margin-bottom:6px"><span style="color:var(--muted)">إجمالي المدفوعات:</span><strong style="color:#fbbf24">'+(u.total_paid||0)+' ج.م</strong></div>'+
        '<div style="display:flex;justify-content:space-between;font-size:12px"><span style="color:var(--muted)">آخر تسجيل دخول:</span><span style="font-family:var(--font-en)">'+esc((u.last_login||'—').slice(0,16).replace('T',' '))+'</span></div>'+
      '</div>'+
      '<div class="dt-card">'+
        '<h4><span>⚙️ إدارة الاشتراك والدور الوظيفي</span></h4>'+
        '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px">'+
          '<div><label class="fl" style="margin-top:0">الدور الوظيفي:</label><select id="dt-role"><option value="basic"'+(u.role_id==='basic'?' selected':'')+'>مشترك أساسي</option><option value="pro"'+(u.role_id==='pro'?' selected':'')+'>مشترك احترافي (PRO)</option><option value="admin"'+(u.role_id==='admin'?' selected':'')+'>مدير النظام</option></select></div>'+
          '<div><label class="fl" style="margin-top:0">الباقة:</label><select id="dt-plan"><option value="Basic"'+(u.plan_name==='Basic'?' selected':'')+'>Basic</option><option value="PRO"'+(u.plan_name==='PRO'?' selected':'')+'>PRO</option><option value="Enterprise"'+(u.plan_name==='Enterprise'?' selected':'')+'>Enterprise</option></select></div>'+
          '<div><label class="fl" style="margin-top:0">الحالة:</label><select id="dt-status"><option value="active"'+(u.subscription_status==='active'?' selected':'')+'>نشط (Active)</option><option value="pending"'+(u.subscription_status==='pending'?' selected':'')+'>قيد الانتظار</option><option value="suspended"'+(u.subscription_status==='suspended'?' selected':'')+'>موقوف</option></select></div>'+
        '</div>'+
        '<div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-top:14px">'+
          '<span style="font-size:12px;color:var(--muted)">تاريخ الانتهاء: <strong style="color:var(--text);font-family:var(--font-en)">'+esc(u.subscription_expiry||'—')+'</strong></span>'+
          '<div class="topbar-group">'+
            '<button class="btn btn-gold btn-sm" onclick="renewFromDetail('+u.id+')">🔄 تجديد +30 يوم</button>'+
            '<button class="btn btn-ok btn-sm" onclick="saveSubscriberDetail('+u.id+')">💾 حفظ التعديلات</button>'+
          '</div>'+
        '</div>'+
      '</div>'+
    '</div>'+

    '<div class="grant-panel">'+
      '<div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap">'+
        '<strong style="font-size:13.5px;color:#fcd34d">🎁 منح مهمة مجانية للمستخدم (بدون دفع)</strong>'+
        '<div class="quota-strip">'+
          '<span class="q-pill">CV: '+(u.cv_quota||0)+'</span><span class="q-pill">ATS: '+(u.ats_quota||0)+'</span><span class="q-pill">CL: '+(u.cl_quota||0)+'</span><span class="q-pill">LI: '+(u.linkedin_quota||0)+'</span><span class="q-pill">IV: '+(u.interview_quota||0)+'</span><span class="q-pill">Jobs: '+(u.jobs_quota||0)+'</span>'+
        '</div>'+
      '</div>'+
      '<input id="dt-grant-note" placeholder="ملاحظة اختيارية (مثلاً: منحة مجانية / تجربة عميل)" style="margin-top:10px" />'+
      '<div class="grant-grid">'+
        '<button class="g-btn gb-cv" onclick="grantFromDetail('+u.id+',\\'cv\\',1)">📄 +1 سيرة ذاتية مجانية</button>'+
        '<button class="g-btn gb-ats" onclick="grantFromDetail('+u.id+',\\'ats\\',1)">🎯 +1 فحص ATS مجاني</button>'+
        '<button class="g-btn gb-cl" onclick="grantFromDetail('+u.id+',\\'cl\\',1)">✉️ +1 خطاب تقديم مجاني</button>'+
        '<button class="g-btn gb-li" onclick="grantFromDetail('+u.id+',\\'linkedin\\',1)">💼 +1 تحسين LinkedIn مجاني</button>'+
        '<button class="g-btn gb-iv" onclick="grantFromDetail('+u.id+',\\'interview\\',1)">🎤 +1 تجهيز انترفيو مجاني</button>'+
        '<button class="g-btn gb-jobs" onclick="grantFromDetail('+u.id+',\\'jobs\\',10)">🔍 +10 فرص عمل مجانية</button>'+
        '<button class="g-btn gb-all" onclick="grantFromDetail('+u.id+',\\'career_complete\\',1)">🏆 +1 فرصتك الكاملة™</button>'+
      '</div>'+
    '</div>'+

    '<div class="dt-grid2">'+
      '<div class="dt-card">'+
        '<h4><span>🔑 صلاحيات المشترك الفردية</span><button class="btn btn-sm" style="font-size:10.5px;padding:3px 8px" onclick="resetSubPerms('+u.id+')">استعادة صلاحيات الدور</button></h4>'+
        '<div style="display:flex;flex-direction:column;gap:7px" id="dt-perms">'+
          ALL_PERMS_META.map(([k,lbl])=>'<label class="perm-row"><span>'+lbl+'</span><input type="checkbox" style="width:16px;height:16px;accent-color:#f59e0b" value="'+k+'" '+(effPerms.includes(k)?'checked':'')+' /></label>').join('')+
        '</div>'+
      '</div>'+
      '<div class="dt-card">'+
        '<h4><span>🕘 سجل النشاط والعمليات الأخيرة</span></h4>'+
        '<div style="max-height:290px;overflow-y:auto">'+
          (logs.length ? logs.map(l=>'<div class="log-row"><div><strong style="font-size:12.5px">'+esc(l.title)+'</strong><div style="font-size:11px;color:var(--muted);margin-top:2px">'+esc(l.details||'')+'</div></div><small style="font-family:var(--font-en);font-size:10.5px;color:var(--muted);white-space:nowrap">'+esc((l.created_at||'').slice(0,16).replace('T',' '))+'</small></div>').join('') : '<div style="color:var(--muted);font-size:12.5px;text-align:center;padding:24px">لا توجد عمليات مسجّلة بعد.</div>')+
        '</div>'+
      '</div>'+
    '</div>'+

    '<div class="dt-card" style="margin-top:14px">'+
      '<h4><span>🔑 تعيين / إعادة تعيين كلمة مرور المشترك</span></h4>'+
      '<div style="display:flex;gap:8px;flex-wrap:wrap">'+
        '<input id="dt-new-pw" type="password" placeholder="أدخل كلمة مرور جديدة (6 أحرف فأكثر)..." style="flex:1;min-width:220px" />'+
        '<button class="btn btn-primary btn-sm" onclick="adminResetPw('+u.id+')">حفظ كلمة المرور</button>'+
      '</div>'+
      '<small style="color:var(--muted);display:block;margin-top:6px">مطلوب مرة واحدة للحسابات المنقولة من المنصة القديمة لتشفيرها بصيغة Cloudflare Workers السريعة.</small>'+
    '</div>'+

    '<div class="dt-card" style="margin-top:14px">'+
      '<h4><span>📁 مخرجات وجلسات العميل المحفوظة (معاينة وتحميل) <span class="q-pill">'+outs.length+'</span></span><button class="btn btn-danger btn-sm" onclick="deleteSub('+u.id+');closeModal(\\'sub-detail-modal\\')">حذف الحساب</button></h4>'+
      (outs.length ? outs.map(o=>'<div class="log-row"><strong>'+esc(o.title)+'</strong><small style="color:var(--muted)">'+esc(o.service_type)+' • '+esc((o.created_at||'').slice(0,16).replace('T',' '))+'</small></div>').join('') : '<div style="color:var(--muted);font-size:12.5px;text-align:center;padding:18px;border:1px dashed var(--border);border-radius:10px">لا توجد مخرجات محفوظة لهذا العميل حتى الآن.</div>')+
    '</div>';
}

async function saveSubscriberDetail(id){
  const perms = Array.from(document.querySelectorAll('#dt-perms input[type=checkbox]:checked')).map(i=>i.value);
  await fetch('/api/subscribers/'+id, {
    method:'PUT', headers:authHeaders(),
    body: JSON.stringify({
      role_id: document.getElementById('dt-role').value,
      plan_name: document.getElementById('dt-plan').value,
      subscription_status: document.getElementById('dt-status').value,
      custom_permissions: perms,
    })
  });
  toast('تم حفظ التعديلات والصلاحيات بنجاح ✅');
  loadCRM(); openSubscriberDetail(id);
}
async function resetSubPerms(id){
  await fetch('/api/subscribers/'+id, {
    method:'PUT', headers:authHeaders(),
    body: JSON.stringify({
      role_id: document.getElementById('dt-role').value,
      plan_name: document.getElementById('dt-plan').value,
      subscription_status: document.getElementById('dt-status').value,
      custom_permissions: null,
    })
  });
  toast('تمت استعادة صلاحيات الدور الافتراضية ✅');
  openSubscriberDetail(id);
}
async function renewFromDetail(id){
  const r = await fetch('/api/subscribers/'+id+'/renew', { method:'POST', headers:authHeaders() });
  const d = await r.json().catch(()=>({}));
  if (r.ok) toast('تم التجديد حتى ' + d.subscription_expiry + ' ✅');
  loadCRM(); openSubscriberDetail(id);
}
async function adminResetPw(id){
  const pw = (document.getElementById('dt-new-pw')?.value || '').trim();
  if (pw.length < 6) { toast('كلمة المرور يجب أن تكون 6 أحرف على الأقل'); return; }
  const r = await fetch('/api/subscribers/'+id+'/reset-password', {
    method:'POST', headers:authHeaders(),
    body: JSON.stringify({ new_password: pw })
  });
  const d = await r.json().catch(()=>({}));
  if (r.ok) {
    document.getElementById('dt-new-pw').value = '';
    toast('تم تعيين كلمة المرور الجديدة بنجاح ✅ — يمكنه الدخول الآن');
    openSubscriberDetail(id);
  } else {
    toast(d.detail || 'تعذر تعيين كلمة المرور');
  }
}
async function grantFromDetail(id, task, amount){
  const note = (document.getElementById('dt-grant-note')?.value || '').trim();
  const r = await fetch('/api/subscribers/'+id+'/grant-task', {
    method:'POST', headers:authHeaders(),
    body: JSON.stringify({ task_type:task, amount, note })
  });
  if (r.ok) toast('تم منح الرصيد المجاني بنجاح ✅');
  loadCRM(); openSubscriberDetail(id);
}
async function createSubscriber(){
  const err = document.getElementById('sub-err'); err.className='alert err';
  const r = await fetch('/api/subscribers', {
    method:'POST', headers:authHeaders(),
    body: JSON.stringify({
      full_name: document.getElementById('sub-name').value.trim(),
      email: document.getElementById('sub-email').value.trim(),
      username: document.getElementById('sub-user').value.trim(),
      password: document.getElementById('sub-pass').value || 'HirePath@2027',
      role_id: document.getElementById('sub-role').value,
      phone: document.getElementById('sub-phone').value.trim(),
    })
  });
  const d = await r.json().catch(()=>({}));
  if(!r.ok){ err.textContent = d.detail || 'فشلت الإضافة'; err.className='alert err show'; return; }
  closeModal('sub-modal'); toast('تم إضافة المشترك بنجاح ✅'); loadCRM();
}
async function updateSubRole(id, role){
  await fetch('/api/subscribers/'+id, { method:'PUT', headers:authHeaders(), body:JSON.stringify({ role_id:role, subscription_status:'active' }) });
  toast('تم تحديث الدور ✅'); loadCRM();
}
async function renewSub(id){
  const r = await fetch('/api/subscribers/'+id+'/renew', { method:'POST', headers:authHeaders() });
  const d = await r.json().catch(()=>({}));
  if(r.ok) toast('تم التجديد حتى ' + d.subscription_expiry + ' ✅');
  loadCRM();
}
async function grantSub(id, task){
  await fetch('/api/subscribers/'+id+'/grant-task', { method:'POST', headers:authHeaders(), body:JSON.stringify({ task_type:task, amount:1 }) });
  toast('تم منح رصيد +1 ✅'); loadCRM();
}
async function deleteSub(id){
  if(!confirm('تأكيد حذف هذا المستخدم نهائياً؟')) return;
  const r = await fetch('/api/subscribers/'+id, { method:'DELETE', headers:authHeaders() });
  const d = await r.json().catch(()=>({}));
  if(!r.ok){ toast(d.detail || 'تعذر الحذف'); return; }
  toast('تم الحذف'); loadCRM();
}
async function loadRBAC(){
  const r = await fetch('/api/roles-permissions', { headers:authHeaders() });
  if(!r.ok) return;
  const d = await r.json();
  const perms = d.all_permissions || [];
  document.getElementById('rbac-list').innerHTML = (d.roles||[]).map(role => {
    const rc = role.role_id==='admin' ? 'pr-admin' : (role.role_id==='pro' ? 'pr-pro' : 'pr-basic');
    return '<div class="rbac-card" data-role="'+esc(role.role_id)+'">'+
      '<div style="display:flex;justify-content:space-between;align-items:center;gap:10px;padding-bottom:10px;border-bottom:1px solid var(--border)">'+
        '<div><span class="pill-role '+rc+'">'+esc(role.role_id)+'</span> <strong style="font-size:14.5px;margin-inline-start:6px">'+esc(role.name_ar)+'</strong><div style="font-size:11.5px;color:var(--muted);margin-top:3px">'+esc(role.description_ar||'')+'</div></div>'+
        '<button class="btn btn-primary btn-sm" onclick="saveRBAC(\\''+esc(role.role_id)+'\\')">💾 حفظ</button>'+
      '</div>'+
      '<div style="display:flex;flex-direction:column;gap:7px">'+
      perms.map(p => '<label class="perm-row"><span>'+esc(p.label_ar)+'</span><input type="checkbox" style="width:16px;height:16px;accent-color:#0ea5e9" value="'+esc(p.key)+'" '+(role.permissions.includes(p.key)?'checked':'')+' /></label>').join('')+
      '</div></div>';
  }).join('');
}
async function saveRBAC(roleId){
  const box = document.querySelector('[data-role="'+roleId+'"]');
  const checked = Array.from(box.querySelectorAll('input[type=checkbox]:checked')).map(i=>i.value);
  await fetch('/api/roles/'+roleId+'/permissions', { method:'PUT', headers:authHeaders(), body:JSON.stringify({ permissions:checked }) });
  toast('تم حفظ صلاحيات ' + roleId + ' ✅');
}
async function loadMessages(){
  const r = await fetch('/api/admin/messages', { headers:authHeaders() });
  if(!r.ok) return;
  const d = await r.json();
  const list = d.messages || [];
  document.getElementById('msgs-list').innerHTML = list.length ? list.map(m =>
    '<div class="msg-card"><div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center"><strong style="font-size:14.5px">'+esc(m.subject)+'</strong><span class="q-pill">'+esc((m.created_at||'').slice(0,16).replace('T',' '))+'</span></div><div style="font-size:12px;color:#38bdf8;font-weight:700">👤 '+esc(m.name)+' • '+esc(m.email)+'</div><p style="margin:4px 0 0;font-size:13px;line-height:1.7;color:var(--text-soft)">'+esc(m.message)+'</p></div>'
  ).join('') : '<div class="subbox" style="text-align:center;color:var(--muted)">لا توجد رسائل واردة بعد.</div>';
}

init();
</script>
</body>
</html>`;
