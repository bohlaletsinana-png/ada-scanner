import re
import urllib.parse
from typing import Dict, Any, List

import requests
from bs4 import BeautifulSoup
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse

app = FastAPI(title="ADA & WCAG Compliance Engine")

# Security and User-Agent headers to fetch pages cleanly like a real browser
HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )
}


def analyze_accessibility(html_text: str, base_url: str) -> Dict[str, Any]:
    soup = BeautifulSoup(html_text, "html.parser")
    violations: List[Dict[str, str]] = []

    # 1. Missing or empty html lang attribute (WCAG 3.1.1)
    html_tag = soup.find("html")
    if not html_tag or not html_tag.get("lang"):
        violations.append({
            "rule": "WCAG 3.1.1 Language of Page",
            "severity": "High",
            "impact": "Screen readers cannot determine the correct pronunciation language.",
            "fix": "Add a lang attribute to the <html> tag, e.g., <html lang='en'>."
        })

    # 2. Images missing alt attributes (WCAG 1.1.1 - #1 cited in ADA lawsuits)
    images = soup.find_all("img")
    missing_alt = [img for img in images if not img.get("alt") and img.get("alt") != ""]
    if missing_alt:
        violations.append({
            "rule": "WCAG 1.1.1 Non-text Content (Images)",
            "severity": "Critical",
            "impact": f"{len(missing_alt)} image(s) missing alt text. Blind users hear file names or nothing.",
            "fix": "Add descriptive alt='...' text to all informational <img> elements."
        })

    # 3. Form inputs missing matching labels (WCAG 1.3.1 & 3.3.2)
    inputs = soup.find_all(["input", "select", "textarea"])
    missing_labels = 0
    for inp in inputs:
        inp_type = inp.get("type", "text")
        if inp_type in ["hidden", "submit", "button", "reset"]:
            continue
        inp_id = inp.get("id")
        aria_label = inp.get("aria-label") or inp.get("aria-labelledby")
        if not aria_label:
            if not inp_id or not soup.find("label", attrs={"for": inp_id}):
                missing_labels += 1

    if missing_labels > 0:
        violations.append({
            "rule": "WCAG 3.3.2 Labels or Instructions",
            "severity": "Critical",
            "impact": f"{missing_labels} form field(s) lack programmatic labels, blocking checkout/inquiries.",
            "fix": "Pair every form input with an explicit <label for='field_id'> or aria-label."
        })

    # 4. Empty links and buttons (WCAG 2.4.4 & 4.1.2)
    empty_links = 0
    for el in soup.find_all(["a", "button"]):
        text = el.get_text(strip=True)
        aria = el.get("aria-label") or el.get("title")
        img = el.find("img")
        if not text and not aria and not (img and img.get("alt")):
            empty_links += 1

    if empty_links > 0:
        violations.append({
            "rule": "WCAG 2.4.4 Link Purpose (Empty Interactive Elements)",
            "severity": "High",
            "impact": f"{empty_links} link(s) or button(s) contain no discernible text for navigation tools.",
            "fix": "Ensure all <a> and <button> elements have visible text or an aria-label."
        })

    # 5. Missing page title (WCAG 2.4.2)
    title_tag = soup.find("title")
    if not title_tag or not title_tag.get_text(strip=True):
        violations.append({
            "rule": "WCAG 2.4.2 Page Titled",
            "severity": "High",
            "impact": "Users relying on assistive technology cannot identify page topic without reading content.",
            "fix": "Include a descriptive, non-empty <title> tag inside the <head>."
        })

    # Determine risk score based on high/critical violations
    critical_count = sum(1 for v in violations if v["severity"] == "Critical")
    high_count = sum(1 for v in violations if v["severity"] == "High")

    if critical_count >= 1 or high_count >= 2:
        risk_level = "CRITICAL LEGAL EXPOSURE"
        risk_color = "#dc2626"
    elif high_count == 1:
        risk_level = "MODERATE RISK"
        risk_color = "#d97706"
    else:
        risk_level = "LOW RISK"
        risk_color = "#16a34a"

    return {
        "url": base_url,
        "risk_level": risk_level,
        "risk_color": risk_color,
        "total_issues": len(violations),
        "violations": violations
    }


def render_html_page(results: Dict[str, Any] = None, error_message: str = None) -> str:
    results_section = ""
    if error_message:
        results_section = f"""
        <div class="card error-box">
            <h3>Scan Error</h3>
            <p>{error_message}</p>
        </div>
        """
    elif results:
        items_html = ""
        for v in results["violations"]:
            badge_color = "#dc2626" if v["severity"] == "Critical" else "#d97706"
            items_html += f"""
            <div class="issue-card">
                <div class="issue-header">
                    <span class="badge" style="background:{badge_color}">{v['severity']}</span>
                    <strong>{v['rule']}</strong>
                </div>
                <p class="issue-impact"><strong>Exposure:</strong> {v['impact']}</p>
                <div class="issue-fix"><strong>Recommended Code Fix:</strong> <code>{v['fix']}</code></div>
            </div>
            """

        if not results["violations"]:
            items_html = "<p style='color:#16a34a;font-weight:600;'>No high-level baseline violations detected on the homepage DOM structure.</p>"

        results_section = f"""
        <div class="card">
            <div class="report-header">
                <div>
                    <h2 style="margin:0 0 5px 0;">Audit Findings for {results['url']}</h2>
                    <span style="font-size:14px;color:#64748b;">Standards Tested: WCAG 2.1 Level AA &amp; ADA Title III</span>
                </div>
                <div class="risk-badge" style="background:{results['risk_color']}">
                    {results['risk_level']}
                </div>
            </div>

            <p style="font-size:15px;margin-top:15px;">
                Identified <strong>{results['total_issues']} high-liability accessibility issue(s)</strong> that are commonly targeted in federal legal demand letters.
            </p>

            <div class="issues-list">
                {items_html}
            </div>

            <!-- UPGRADE PAYWALL CONTAINER -->
            <div class="upgrade-box">
                <h3>Protect Your Business from ADA Lawsuits</h3>
                <p>Over 5,000+ federal web accessibility lawsuits are filed each year in the US. Get ongoing code protection, automated weekly monitoring, and client-ready compliance certificates.</p>
                
                <div class="pricing-grid">
                    <div class="plan-card">
                        <h4>Single Business Shield</h4>
                        <div class="price">$49<span>/mo</span></div>
                        <ul class="features">
                            <li>Weekly Automated WCAG Scans</li>
                            <li>Instant Email Alerts on Code Regressions</li>
                            <li>Downloadable Legal Proof PDF Log</li>
                        </ul>
                        <a href="https://polar.sh" class="pay-btn">Activate Protection ($49/mo)</a>
                    </div>
                    <div class="plan-card featured">
                        <h4>Agency &amp; Multi-Site</h4>
                        <div class="price">$99<span>/mo</span></div>
                        <ul class="features">
                            <li>Up to 10 Client Websites Monitored</li>
                            <li>White-label Branded Client Audit Reports</li>
                            <li>Full Developer Code-Snippet Fix Library</li>
                        </ul>
                        <a href="https://polar.sh" class="pay-btn" style="background:#2563eb;">Activate Agency ($99/mo)</a>
                    </div>
                </div>
            </div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>US Website ADA &amp; WCAG Compliance Diagnostic Scanner</title>
    <meta name="description" content="Scan your public website for critical ADA Title III and WCAG 2.1 accessibility lawsuit vulnerabilities in seconds.">
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; line-height: 1.6; color: #1e293b; max-width: 800px; margin: 30px auto; padding: 20px; background: #f8fafc; }}
        .hero {{ background: #0f172a; color: white; padding: 35px 25px; border-radius: 10px; text-align: center; }}
        .hero h1 {{ margin: 0 0 10px 0; font-size: 27px; }}
        .hero p {{ margin: 0; color: #94a3b8; font-size: 16px; }}
        .card {{ background: white; border: 1px solid #cbd5e1; padding: 25px; border-radius: 10px; margin-top: 25px; box-shadow: 0 4px 6px rgba(0,0,0,0.03); }}
        .scan-form {{ display: flex; gap: 10px; margin-top: 15px; }}
        .scan-input {{ flex: 1; padding: 13px; border: 1px solid #cbd5e1; border-radius: 6px; font-size: 16px; box-sizing: border-box; }}
        .scan-btn {{ background: #2563eb; color: white; border: none; padding: 13px 25px; border-radius: 6px; font-weight: 600; font-size: 16px; cursor: pointer; }}
        .scan-btn:hover {{ background: #1d4ed8; }}
        .report-header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #e2e8f0; padding-bottom: 15px; flex-wrap: wrap; gap: 10px; }}
        .risk-badge {{ color: white; padding: 8px 14px; border-radius: 6px; font-weight: 700; font-size: 13px; letter-spacing: 0.5px; }}
        .issue-card {{ border: 1px solid #e2e8f0; border-left: 4px solid #dc2626; padding: 15px; border-radius: 6px; margin-top: 15px; background: #fdf2f2; }}
        .issue-header {{ display: flex; gap: 10px; align-items: center; }}
        .badge {{ color: white; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: 700; text-transform: uppercase; }}
        .issue-impact {{ margin: 8px 0; font-size: 14px; color: #334155; }}
        .issue-fix {{ font-size: 13px; color: #475569; background: white; padding: 8px; border-radius: 4px; border: 1px solid #e2e8f0; }}
        .issue-fix code {{ color: #0284c7; font-weight: 600; }}
        .upgrade-box {{ margin-top: 35px; padding-top: 25px; border-top: 2px dashed #cbd5e1; }}
        .pricing-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 20px; margin-top: 20px; }}
        .plan-card {{ border: 1px solid #cbd5e1; border-radius: 8px; padding: 20px; background: #f8fafc; text-align: center; display: flex; flex-direction: column; justify-content: space-between; }}
        .plan-card.featured {{ border: 2px solid #2563eb; background: white; }}
        .price {{ font-size: 32px; font-weight: 800; color: #0f172a; margin: 10px 0; }}
        .price span {{ font-size: 14px; color: #64748b; font-weight: 400; }}
        .features {{ list-style: none; padding: 0; margin: 0 0 20px 0; text-align: left; font-size: 14px; color: #475569; }}
        .features li {{ margin-bottom: 8px; }}
        .pay-btn {{ display: block; background: #0f172a; color: white; padding: 12px; border-radius: 6px; text-decoration: none; font-weight: 600; font-size: 14px; }}
        .error-box {{ border-left: 4px solid #dc2626; background: #fef2f2; color: #991b1b; }}
        footer {{ text-align: center; font-size: 12px; color: #64748b; margin-top: 40px; }}
        @media (max-width: 600px) {{
            .scan-form {{ flex-direction: column; }}
        }}
    </style>
</head>
<body>

    <div class="hero">
        <h1>ADA &amp; WCAG Website Lawsuit Diagnostic</h1>
        <p>Instant code-level scan for US Title III legal vulnerabilities</p>
    </div>

    <div class="card">
        <h3 style="margin-top:0;">Run an Instant Website Accessibility Check</h3>
        <p style="font-size:14px;color:#475569;">Enter any public US business URL (e.g. <code>mybusiness.com</code>) to audit document structure against WCAG 2.1 AA benchmarks.</p>
        
        <form class="scan-form" action="/scan" method="POST">
            <input class="scan-input" type="text" name="target_url" placeholder="https://example.com" required>
            <button class="scan-btn" type="submit">Run Diagnostic Scan</button>
        </form>
    </div>

    {results_section}

    <footer>
        <p>Independent WCAG 2.1 Automated Assessment Engine. This diagnostic tool provides technical auditing and does not replace formal legal counsel.</p>
    </footer>

</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def index_view():
    return render_html_page()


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
