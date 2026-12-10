"""The RESAAS welcome page served at '/' of a backend (the project's urls.py).

Public and static: no data, no session, no tenant. Its texts are canonical
English translated with Translate.tdc (pt-pt in saas/lang/ptpt.py), in the
language the request asks for (the L header, else LANGUAGE_CODE).
"""
import html

from django.conf import settings
from django.http import HttpResponse
from django.urls import reverse

from django_resaas.saas.core.utils.translate import Translate

_PAGE = """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RESAAS</title>
<style>
  :root {{ --ink:#0f172a; --muted:#64748b; --brand:#4f46e5; --brand2:#06b6d4; --card:#ffffff; }}
  * {{ box-sizing:border-box; }}
  html,body {{ margin:0; height:100%; font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; color:var(--ink); }}
  body {{
    min-height:100vh; display:flex; flex-direction:column;
    background:radial-gradient(1100px 600px at 10% -10%, #c7d2fe 0%, transparent 60%),
               radial-gradient(900px 500px at 110% 10%, #a5f3fc 0%, transparent 55%),
               linear-gradient(180deg,#f8fafc 0%,#eef2ff 100%);
  }}
  header {{ display:flex; align-items:center; justify-content:space-between; padding:24px 6vw; }}
  .logo {{ font-weight:800; letter-spacing:.12em; font-size:20px;
           background:linear-gradient(90deg,var(--brand),var(--brand2)); -webkit-background-clip:text; background-clip:text; color:transparent; }}
  .status {{ font-size:13px; color:var(--muted); display:flex; align-items:center; gap:8px; }}
  .dot {{ width:9px; height:9px; border-radius:50%; background:#22c55e; box-shadow:0 0 0 4px #dcfce7; }}
  main {{ flex:1; padding:24px 6vw 48px; display:flex; flex-direction:column; justify-content:center; }}
  .hero {{ max-width:820px; }}
  .eyebrow {{ display:inline-block; padding:6px 12px; border-radius:999px; background:#e0e7ff; color:var(--brand);
             font-size:13px; font-weight:600; margin-bottom:18px; }}
  h1 {{ font-size:clamp(34px,5vw,58px); line-height:1.08; margin:0 0 18px; letter-spacing:-.02em; }}
  h1 span {{ background:linear-gradient(90deg,var(--brand),var(--brand2)); -webkit-background-clip:text; background-clip:text; color:transparent; }}
  .lead {{ font-size:clamp(16px,2vw,20px); color:var(--muted); max-width:640px; line-height:1.55; margin:0 0 30px; }}
  .actions {{ display:flex; gap:12px; flex-wrap:wrap; }}
  .btn {{ text-decoration:none; padding:12px 20px; border-radius:12px; font-weight:600; font-size:15px; }}
  .btn-primary {{ background:var(--brand); color:#fff; box-shadow:0 10px 25px -10px rgba(79,70,229,.7); }}
  .btn-ghost {{ background:#fff; color:var(--ink); border:1px solid #e2e8f0; }}
  .features {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:18px; margin-top:56px; max-width:1100px; }}
  .card {{ background:var(--card); border:1px solid #e2e8f0; border-radius:18px; padding:24px;
           box-shadow:0 1px 2px rgba(15,23,42,.04), 0 12px 30px -18px rgba(15,23,42,.18); }}
  .icon {{ width:44px; height:44px; border-radius:12px; display:grid; place-items:center; margin-bottom:14px;
           background:linear-gradient(135deg,#e0e7ff,#cffafe); color:var(--brand); font-weight:800; }}
  .card h3 {{ margin:0 0 8px; font-size:17px; }}
  .card p {{ margin:0; color:var(--muted); font-size:14.5px; line-height:1.55; }}
  footer {{ padding:20px 6vw; color:var(--muted); font-size:13px; border-top:1px solid #e2e8f0; background:rgba(255,255,255,.6); }}
  @media (prefers-color-scheme: dark) {{
    :root {{ --ink:#e2e8f0; --muted:#94a3b8; --card:#0f172a; }}
    body {{ background:linear-gradient(180deg,#0b1020 0%,#111827 100%); }}
    .btn-ghost {{ background:#0f172a; color:#e2e8f0; border-color:#1e293b; }}
    .card {{ border-color:#1e293b; }}
    footer {{ background:rgba(15,23,42,.6); border-color:#1e293b; }}
  }}
</style>
</head>
<body>
<header>
  <div class="logo">RESAAS</div>
  <div class="status"><span class="dot"></span>{status_label}: {status_value}</div>
</header>

<main>
  <section class="hero">
    <span class="eyebrow">{eyebrow}</span>
    <h1>{welcome} <span>RESAAS</span></h1>
    <p class="lead">{lead}</p>
    <div class="actions">
      <a class="btn btn-primary" href="{admin_url}">{administration}</a>
      <a class="btn btn-ghost" href="{api_url}">{api_label}</a>
    </div>
  </section>

  <section class="features">
    <article class="card">
      <div class="icon">01</div>
      <h3>{f1_title}</h3>
      <p>{f1_text}</p>
    </article>
    <article class="card">
      <div class="icon">02</div>
      <h3>{f2_title}</h3>
      <p>{f2_text}</p>
    </article>
    <article class="card">
      <div class="icon">03</div>
      <h3>{f3_title}</h3>
      <p>{f3_text}</p>
    </article>
  </section>
</main>

<footer>{footer}</footer>
</body>
</html>
"""


def home(request):
    def t(text):
        return html.escape(str(Translate.tdc(request, text)))

    try:
        admin_url = reverse("admin:index")
    except Exception:
        admin_url = "/admin/"

    body = _PAGE.format(
        lang=html.escape(str(getattr(settings, "LANGUAGE_CODE", "en")).split("-")[0] or "en"),
        status_label=t("Platform status"),
        status_value=t("Running"),
        eyebrow=t("Multi-tenant business platform"),
        welcome=t("Welcome to"),
        lead=t("Build and run your business systems on one secure, modular platform."),
        administration=t("Administration"),
        api_label=t("API"),
        admin_url=html.escape(admin_url),
        api_url="/api/",
        f1_title=t("Entities and branches, isolated by design"),
        f1_text=t("Each organisation (Entity) and its branches are isolated. Nobody sees data outside their scope."),
        f2_title=t("Permissions, not roles"),
        f2_text=t("Access comes from the capabilities each user is granted, enforced on the server."),
        f3_title=t("Modules that plug in"),
        f3_text=t("Activate only the modules each organisation needs, with their own dashboards and reports."),
        footer=t("RESAAS platform. All rights reserved."),
    )
    return HttpResponse(body, content_type="text/html; charset=utf-8")
