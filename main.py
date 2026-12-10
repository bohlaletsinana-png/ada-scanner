import html
import urllib.parse
from typing import Dict, Any, List, Optional

import requests
from bs4 import BeautifulSoup
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse

app = FastAPI(title="ShieldScan ADA & WCAG Compliance Engine")

POLAR_49_LINK = "https://buy.polar.sh/polar_cl_RyHgdLvkA8eoS8XNbDRiy6rkCnjyUa7hz98mp0DdZQx"
POLAR_99_LINK = "https://buy.polar.sh/polar_cl_K5Nrqfrdr7uOXZbfC86Y58Fq3074hRwXkFpA72OAU5X"
SUPPORT_EMAIL = "bohlaletsinana@gmail.com"

HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )
}

BASE_CSS = """
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; line-height: 1.6; color: #1e293b; max-width: 820px; margin: 30px auto; padding: 20px; background: #f8fafc; }
.hero { background: #0f172a; color: white; padding: 35px 25px; border-radius: 10px; text-align: center; }
.hero h1 { margin: 0 0 10px 0; font-size: 26px; }
.hero p { margin: 0; color: #94a3b8; font-size: 15px; }
.card { background: white; border: 1px solid #cbd5e1; padding: 25px; border-radius: 10px; margin-top: 22px; box-shadow: 0 4px 6px rgba(0,0,0,0.03); }
.success-banner { background: #ecfdf5; border: 1px solid #10b981; color: #065f46; padding: 18px; border-radius: 8px; margin-top: 20px; }
.scan-form { display: flex; gap: 10px; margin-top: 15px; }
.scan-input { flex: 1; padding: 13px; border: 1px solid #cbd5e1; border-radius: 6px; font-size: 16px; box-sizing: border-box; }
.scan-btn { background: #2563eb; color: white; border: none; padding: 13px 25px; border-radius: 6px; font-weight: 600; font-size: 16px; cursor: pointer; }
.scan-btn:hover { background: #1d4ed8; }
.print-btn { background: #0f172a; color: white; border: none; padding: 9px 16px; border-radius: 6px; font-weight: 600; font-size: 13px; cursor: pointer; margin-top: 10px; }
.report-header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #e2e8f0; padding-bottom: 15px; flex-wrap: wrap; gap: 12px; }
.score-pill { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.score-num { font-size: 22px; font-weight: 800; color: #0f172a; background: #f1f5f9; padding: 6px 12px; border-radius: 6px; }
.risk-badge { color: white; padding: 8px 14px; border-radius: 6px; font-weight: 700; font-size: 12px; letter-spacing: 0.5px; }
.issue-card { border: 1px solid #e2e8f0; border-left: 4px solid #dc2626; padding: 15px; border-radius: 6px; margin-top: 15px; background: #fdf2f2; }
.issue-card.mod { border-left-color: #d97706; background: #fffbeb; }
.issue-header { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
.badge { color: white; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: 700; text-transform: uppercase; }
.issue-impact { margin: 8px 0; font-size: 14px; color: #334155; }
.issue-sample { font-size: 12px; color: #475569; background: #f8fafc; padding: 8px; border-radius: 4px; border: 1px solid #e2e8f0; margin-bottom: 8px; overflow-x: auto; }
.issue-fix { font-size: 13px; color: #475569; background: white; padding: 9px; border-radius: 4px; border: 1px solid #e2e8f0; }
.issue-fix code { color: #0284c7; font-weight: 600; word-break: break-word; }
.pricing-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 20px; margin-top: 20px; }
.plan-card { border: 1px solid #cbd5e1; border-radius: 8px; padding: 20px; background: #f8fafc; text-align: center; display: flex; flex-direction: column; justify-content: space-between; }
.plan-card.featured { border: 2px solid #2563eb; background: white; }
.price { font-size: 32px; font-weight: 800; color: #0f172a; margin: 10px 0; }
.price span { font-size: 14px; color: #64748b; font-weight: 400; }
.features { list-style: none; padding: 0; margin: 0 0 20px 0; text-align: left; font-size: 14px; color: #475569; }
.features li { margin-bottom: 8px; }
.pay-btn { display: block; background: #0f172a; color: white; padding: 12px; border-radius: 6px; text-decoration: none; font-weight: 600; font-size: 14px; }
.pay-btn.blue { background: #2563eb; }
.error-box { border-left: 4px solid #dc2626; background: #fef2f2; color: #991b1b; }
footer { text-align: center; font-size: 12px; color: #64748b; margin-top: 40px; line-height: 1.8; }
footer a { color: #2563eb; text-decoration: none; margin: 0 6px; }
@media (max-width: 600px) { .scan-form { flex-direction: column; } }
@media print { .no-print { display: none !important; } body { background: white; margin: 0; } .card { border: none; box-shadow: none; } }
"""

PRICING_HTML = f"""
<div class="card no-print">
    <h3 style="margin-top:0;">Ongoing WCAG Monitoring &amp; Compliance Plans</h3>
    <p style="font-size:14px;color:#475569;">Protect your business with automated weekly accessibility scans, code-regression alerts, and client-ready compliance reports.</p>
    <div class="pricing-grid">
        <div class="plan-card">
            <div>
                <h4>Single Business Shield</h4>
                <div class="price">$49<span>/mo</span></div>
                <ul class="features">
                    <li>&#10003; Weekly Automated Site Scans</li>
                    <li>&#10003; Instant Alerts on Broken Code</li>
                    <li>&#10003; Dated WCAG Remediation Log</li>
                </ul>
            </div>
            <a href="{POLAR_49_LINK}" class="pay-btn">Activate Protection ($49/mo)</a>
        </div>
        <div class="plan-card featured">
            <div>
                <h4>Agency &amp; Multi-Site</h4>
                <div class="price">$99<span>/mo</span></div>
                <ul class="features">
                    <li>&#10003; Up to 10 Client Websites Monitored</li>
                    <li>&#10003; Client-Ready Branded PDF Audits</li>
                    <li>&#10003; Priority Code-Fix Guidance</li>
                </ul>
            </div>
            <a href="{POLAR_99_LINK}" class="pay-btn blue">Activate Agency ($99/mo)</a>
        </div>
    </div>
</div>
"""

FOOTER_HTML = f"""
<footer class="no-print">
    <p><strong>ShieldScan ADA</strong> &mdash; Independent WCAG 2.1 Automated Diagnostic Software. This tool provides technical auditing and does not constitute formal legal counsel.</p>
    <p>
        <a href="/">Scanner Home</a> &middot;
        <a href="/terms">Terms of Service</a> &middot;
        <a href="/privacy">Privacy Policy</a> &middot;
        <a href="/refund">Refund Policy</a> &middot;
        <a href="mailto:{SUPPORT_EMAIL}">Support: {SUPPORT_EMAIL}</a>
    </p>
</footer>
"""


def inside_noscript(tag) -> bool:
    return bool(tag.find_parent("noscript"))


def short_snippet(tag) -> str:
    raw = str(tag).replace("\n", " ").strip()
    if len(raw) > 110:
        raw = raw[:107] + "..."
    return raw


def analyze_accessibility(html_text: str, base_url: str) -> Dict[str, Any]:
    soup = BeautifulSoup(html_text, "html.parser")
    violations: List[Dict[str, str]] = []

    # 1. Missing or empty html lang attribute (WCAG 3.1.1)
    html_tag = soup.find("html")
    if not html_tag or not (html_tag.get("lang") or "").strip():
        violations.append({
            "rule": "WCAG 3.1.1 Language of Page",
            "severity": "High",
            "impact": "Screen readers cannot reliably detect the speaking language of the site.",
            "sample": "<html> missing lang attribute",
            "fix": 'Update root tag to <html lang="en">.'
        })

    # 2. Missing page title (WCAG 2.4.2)
    title_tag = soup.find("title")
    if not title_tag or not title_tag.get_text(strip=True):
        violations.append({
            "rule": "WCAG 2.4.2 Page Titled",
            "severity": "High",
            "impact": "Assistive tools cannot announce the page purpose when tabs switch.",
            "sample": "<title> missing or empty inside <head>",
            "fix": "Add a clear <title>Business Name | Service</title> inside <head>."
        })

    # 3. Images missing alt attributes (WCAG 1.1.1) - ignores <noscript> and dynamic bindings
    missing_alt = [
        img for img in soup.find_all("img")
        if not inside_noscript(img)
        and img.get("alt") is None
        and img.get(":alt") is None
        and img.get("v-bind:alt") is None
    ]
    if missing_alt:
        violations.append({
            "rule": "WCAG 1.1.1 Non-text Content (Images)",
            "severity": "Critical",
            "impact": f"{len(missing_alt)} image(s) have no alt attribute. Screen readers skip or read raw filenames.",
            "sample": short_snippet(missing_alt[0]),
            "fix": 'Add descriptive alt="Product description" (or alt="" if purely decorative) on every <img> tag.'
        })

    # 4. Form inputs missing programmatic labels (WCAG 1.3.1 & 3.3.2)
    unlabeled = []
    for inp in soup.find_all(["input", "select", "textarea"]):
        if inside_noscript(inp):
            continue
        inp_type = (inp.get("type") or "text").lower()
        if inp_type in ["hidden", "submit", "button", "reset", "image"]:
            continue
        inp_id = inp.get("id")
        has_aria = bool(inp.get("aria-label") or inp.get("aria-labelledby"))
        has_wrapping_label = bool(inp.find_parent("label"))
        has_for_label = bool(inp_id and soup.find("label", attrs={"for": inp_id}))
        if not (has_aria or has_wrapping_label or has_for_label):
            unlabeled.append(inp)

    if unlabeled:
        violations.append({
            "rule": "WCAG 3.3.2 Form Labels & Instructions",
            "severity": "Critical",
            "impact": f"{len(unlabeled)} form input(s) have no programmatic label, blocking checkout or contact forms.",
            "sample": short_snippet(unlabeled[0]),
            "fix": 'Connect every <input> with <label for="id">Label</label> or add aria-label="Field name".'
        })

    # 5. Empty links and buttons (WCAG 2.4.4 & 4.1.2)
    empty_interactive = []
    for el in soup.find_all(["a", "button"]):
        if inside_noscript(el):
            continue
        text = el.get_text(strip=True)
        aria = el.get("aria-label") or el.get("aria-labelledby") or el.get("title")
        img = el.find("img")
        img_alt = img.get("alt", "").strip() if img else ""
        if not text and not aria and not img_alt:
            empty_interactive.append(el)

    if empty_interactive:
        violations.append({
            "rule": "WCAG 2.4.4 / 4.1.2 Empty Links or Buttons",
            "severity": "High",
            "impact": f"{len(empty_interactive)} interactive link(s)/button(s) have no readable text for screen readers.",
            "sample": short_snippet(empty_interactive[0]),
            "fix": 'Ensure every <a> and <button> contains visible text or an aria-label="Action name".'
        })

    # 6. Mobile viewport zoom lockout (WCAG 1.4.4)
    viewport = soup.find("meta", attrs={"name": lambda v: v and v.lower() == "viewport"})
    if viewport:
        vp_content = (viewport.get("content") or "").lower().replace(" ", "")
        if "user-scalable=no" in vp_content or "user-scalable=0" in vp_content or "maximum-scale=1" in vp_content:
            violations.append({
                "rule": "WCAG 1.4.4 Viewport Zoom Disabled",
                "severity": "Critical",
                "impact": "Low-vision mobile users are blocked from pinching to zoom text.",
                "sample": short_snippet(viewport),
                "fix": 'Remove user-scalable=no and maximum-scale=1 from <meta name="viewport">.'
            })

    # 7. Missing H1 (WCAG 1.3.1 / 2.4.6)
    if not soup.find_all("h1"):
        violations.append({
            "rule": "WCAG 1.3.1 Missing Main Heading (<h1>)",
            "severity": "Moderate",
            "impact": "No primary <h1> landmark heading found for keyboard/screen-reader navigation.",
            "sample": "0 <h1> tags found on page",
            "fix": "Add one clear <h1> heading summarizing the main page topic."
        })

    # 8. Missing <main> landmark (WCAG 1.3.1 / 2.4.1)
    if not soup.find("main") and not soup.find(attrs={"role": "main"}):
        violations.append({
            "rule": "WCAG 2.4.1 Missing Main Content Landmark",
            "severity": "Moderate",
            "impact": "Keyboard and screen-reader users cannot jump directly past header navigation.",
            "sample": "No <main> or role='main' landmark detected",
            "fix": "Wrap primary page content inside a <main>...</main> tag and include a Skip to Content link."
        })

    # 9. Untitled <iframe> embeds (WCAG 4.1.2) - skips hidden <noscript> frames
    iframes = [
        f for f in soup.find_all("iframe")
        if not inside_noscript(f) and not (f.get("title") or f.get("aria-label") or "").strip()
    ]
    if iframes:
        violations.append({
            "rule": "WCAG 4.1.2 Embedded Frame Missing Title",
            "severity": "High",
            "impact": f"{len(iframes)} visible <iframe> embed(s) lack a title attribute.",
            "sample": short_snippet(iframes[0]),
            "fix": 'Add title="Embedded widget description" to every <iframe>.'
        })

    # 10. Data tables missing <th> headers (WCAG 1.3.1)
    bad_tables = [t for t in soup.find_all("table") if not inside_noscript(t) and not t.find("th")]
    if bad_tables:
        violations.append({
            "rule": "WCAG 1.3.1 Table Missing Header Cells",
            "severity": "Moderate",
            "impact": f"{len(bad_tables)} <table> element(s) lack <th> headers for column association.",
            "sample": short_snippet(bad_tables[0]),
            "fix": "Use <th> elements inside <thead> for table column headers."
        })

    score = 100
    for v in violations:
        if v["severity"] == "Critical":
            score -= 18
        elif v["severity"] == "High":
            score -= 11
        else:
            score -= 6
    score = max(10, score)

    critical_count = sum(1 for v in violations if v["severity"] == "Critical")
    high_count = sum(1 for v in violations if v["severity"] == "High")

    if critical_count >= 1 or high_count >= 2:
        risk_level = "CRITICAL LEGAL EXPOSURE"
        risk_color = "#dc2626"
    elif high_count == 1 or len(violations) >= 2:
        risk_level = "MODERATE RISK"
        risk_color = "#d97706"
    else:
        risk_level = "LOW RISK"
        risk_color = "#16a34a"

    return {
        "url": base_url,
        "score": score,
        "risk_level": risk_level,
        "risk_color": risk_color,
        "total_issues": len(violations),
        "violations": violations
    }


def render_html_page(
    results: Dict[str, Any] = None,
    error_message: str = None,
    checkout_id: Optional[str] = None
) -> str:
    checkout_banner = ""
    if checkout_id:
        safe_cid = html.escape(checkout_id)
        checkout_banner = f"""
        <div class="success-banner">
            <strong>Subscription Confirmed!</strong> Thank you for subscribing to ShieldScan ADA (Reference: <code>{safe_cid}</code>). Please email your target domain URL(s) to <a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a> to activate weekly automated monitoring immediately.
        </div>
        """

    results_section = ""
    if error_message:
        safe_err = html.escape(error_message)
        results_section = f"""
        <div class="card error-box">
            <h3>Scan Error</h3>
            <p>{safe_err}</p>
        </div>
        """
    elif results:
        safe_url = html.escape(results["url"])
        items_html = ""
        for v in results["violations"]:
            sev = v["severity"]
            badge_color = "#dc2626" if sev == "Critical" else ("#d97706" if sev == "High" else "#ca8a04")
            card_cls = "issue-card" if sev == "Critical" else "issue-card mod"
            items_html += f"""
            <div class="{card_cls}">
                <div class="issue-header">
                    <span class="badge" style="background:{badge_color}">{html.escape(sev)}</span>
                    <strong>{html.escape(v['rule'])}</strong>
                </div>
                <p class="issue-impact"><strong>Exposure:</strong> {html.escape(v['impact'])}</p>
                <div class="issue-sample"><strong>Detected Element:</strong> <code>{html.escape(v['sample'])}</code></div>
                <div class="issue-fix"><strong>Code Fix:</strong> <code>{html.escape(v['fix'])}</code></div>
            </div>
            """

        if not results["violations"]:
            items_html = "<p style='color:#16a34a;font-weight:600;'>No baseline WCAG 2.1 AA structural violations detected on the scanned URL.</p>"

        results_section = f"""
        <div class="card">
            <div class="report-header">
                <div>
                    <h2 style="margin:0 0 5px 0;word-break:break-all;">Audit Findings for {safe_url}</h2>
                    <span style="font-size:14px;color:#64748b;">10 Automated Checks: WCAG 2.1 AA &amp; ADA Title III</span>
                </div>
                <div class="score-pill">
                    <div class="score-num">{results['score']}/100</div>
                    <div class="risk-badge" style="background:{results['risk_color']}">
                        {results['risk_level']}
                    </div>
                </div>
            </div>

            <button type="button" class="print-btn no-print" onclick="window.print()">Save / Print Audit Report (PDF)</button>

            <p style="font-size:15px;margin-top:15px;">
                Identified <strong>{results['total_issues']} accessibility category issue(s)</strong> on the scanned page.
            </p>

            <div class="issues-list">
                {items_html}
            </div>
        </div>
        {PRICING_HTML}
        """

    home_pricing = "" if results else PRICING_HTML

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ShieldScan ADA | Website Accessibility &amp; WCAG Diagnostic</title>
    <meta name="description" content="Scan any public website for critical ADA Title III and WCAG 2.1 accessibility vulnerabilities and monitor ongoing compliance.">
    <style>{BASE_CSS}</style>
</head>
<body>

    <div class="hero">
        <h1>ShieldScan ADA &amp; WCAG Diagnostic</h1>
        <p>10-Point Code-Level Scan for US Title III Accessibility Risks</p>
    </div>

    {checkout_banner}

    <div class="card no-print">
        <h3 style="margin-top:0;">Run an Instant Website Accessibility Check</h3>
        <p style="font-size:14px;color:#475569;">Enter any public business URL (e.g. <code>mybusiness.com</code>) to audit HTML structure against WCAG 2.1 Level AA benchmarks.</p>
        
        <form class="scan-form" action="/scan" method="POST">
            <input class="scan-input" type="text" name="target_url" placeholder="https://example.com" aria-label="Target website URL" required>
            <button class="scan-btn" type="submit">Run Diagnostic Scan</button>
        </form>
    </div>

    {results_section}

    {home_pricing}

    {FOOTER_HTML}

</body>
</html>
"""


def render_policy_page(title: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} | ShieldScan ADA</title>
    <style>{BASE_CSS}</style>
</head>
<body>
    <div class="hero">
        <h1>{title}</h1>
        <p>ShieldScan ADA Compliance Software</p>
    </div>
    <div class="card">{body}</div>
    {FOOTER_HTML}
</body>
</html>
"""


@app.api_route("/", methods=["GET", "HEAD"], response_class=HTMLResponse)
def index_view(checkout_id: Optional[str] = None):
    return render_html_page(checkout_id=checkout_id)


@app.api_route("/health", methods=["GET", "HEAD"])
def health_view():
    return {"status": "ok"}


@app.get("/terms", response_class=HTMLResponse)
def terms_view():
    return render_policy_page(
        "Terms of Service",
        f"""
        <h3>1. Service Scope</h3>
        <p>ShieldScan ADA provides automated technical diagnostics against WCAG 2.1 Level AA HTML criteria. Reports and monitoring alerts are informational engineering assessments and do not constitute formal legal advice.</p>
        <h3>2. Subscriptions &amp; Billing</h3>
        <p>Paid plans ($49/mo Single Business Shield and $99/mo Agency &amp; Multi-Site) are billed monthly via our Merchant of Record, Polar.sh, and may be canceled at any time from your customer portal.</p>
        <h3>3. Support</h3>
        <p>Questions or technical support requests may be sent to <a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a>.</p>
        """
    )


@app.get("/privacy", response_class=HTMLResponse)
def privacy_view():
    return render_policy_page(
        "Privacy Policy",
        f"""
        <h3>1. Data Processed</h3>
        <p>When you run a diagnostic scan, ShieldScan ADA fetches only publicly accessible HTML from the target URL you provide. Scan results are rendered dynamically and are not sold to third parties.</p>
        <h3>2. Payment Information</h3>
        <p>All billing, card processing, and tax collection are handled securely by Polar.sh. ShieldScan ADA never stores credit card numbers.</p>
        <h3>3. Contact</h3>
        <p>Privacy inquiries may be directed to <a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a>.</p>
        """
    )


@app.get("/refund", response_class=HTMLResponse)
def refund_view():
    return render_policy_page(
        "Refund &amp; Cancellation Policy",
        f"""
        <h3>1. Cancellations</h3>
        <p>You may cancel your monthly ShieldScan ADA subscription at any time before the next billing cycle with zero cancellation fees.</p>
        <h3>2. 14-Day Refund Guarantee</h3>
        <p>If you are unsatisfied with ShieldScan ADA within 14 days of your initial subscription charge, email <a href="mailto:{SUPPORT_EMAIL}">{SUPPORT_EMAIL}</a> with your checkout reference ID for a full refund.</p>
        """
    )


@app.post("/scan", response_class=HTMLResponse)
def scan_view(target_url: str = Form(...)):
    url = target_url.strip()
    if not url.startswith("http://") and not url.startswith("https://"):
        url = "https://" + url

    try:
        parsed = urllib.parse.urlparse(url)
        if not parsed.netloc:
            return render_html_page(error_message="Invalid URL provided. Please enter a valid website address.")

        response = requests.get(url, headers=HTTP_HEADERS, timeout=10, allow_redirects=True)
        if response.status_code >= 400:
            return render_html_page(
                error_message=f"Could not reach {url}. Server returned HTTP status {response.status_code}."
            )

        analysis = analyze_accessibility(response.text, url)
        return render_html_page(results=analysis)

    except requests.exceptions.Timeout:
        return render_html_page(error_message=f"Connection timed out while attempting to reach {url}.")
    except requests.exceptions.RequestException as e:
        return render_html_page(error_message=f"Failed to scan {url}: {str(e)}")
    except Exception as e:
        return render_html_page(error_message=f"An unexpected scanning error occurred: {str(e)}")
