"""Warm editorial SVG HTML report generator for Canadian RRIF Meltdown Drawdown Simulator."""

from __future__ import annotations

from typing import Any, Dict

SHELL = '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="UTF-8" />\n<meta name="viewport" content="width=device-width, initial-scale=1.0" />\n<title>{title}</title>\n<style>\n  :root {{\n    --bg: #fbf7f0;\n    --card: #fffdf8;\n    --ink: #241f1a;\n    --muted: #6c6258;\n    --accent: #b85d2b;\n    --accent2: #2d6a4f;\n    --border: #e6dccf;\n  }}\n  * {{ box-sizing: border-box; }}\n  body {{\n    margin: 0; padding: 32px 18px;\n    background: var(--bg); color: var(--ink);\n    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Georgia, serif;\n    line-height: 1.6;\n  }}\n  .wrap {{ max-width: 980px; margin: 0 auto; }}\n  header {{ border-bottom: 2px solid var(--border); padding-bottom: 18px; margin-bottom: 24px; }}\n  .eyebrow {{ text-transform: uppercase; letter-spacing: 0.12em; font-size: 12px; color: var(--accent); font-weight: 700; }}\n  h1 {{ margin: 6px 0 8px; font-size: 30px; }}\n  .sub {{ color: var(--muted); margin: 0; font-size: 15px; }}\n  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(195px, 1fr)); gap: 14px; margin: 22px 0; }}\n  .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px; }}\n  .kpi .lbl {{ font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.06em; }}\n  .kpi .val {{ font-size: 24px; font-weight: 700; margin-top: 4px; color: var(--ink); }}\n  .kpi .note {{ font-size: 12px; color: var(--accent2); margin-top: 2px; }}\n  .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 22px; margin-bottom: 20px; }}\n  h2 {{ margin: 0 0 12px; font-size: 19px; color: var(--accent); }}\n  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}\n  th, td {{ text-align: left; padding: 9px 10px; border-bottom: 1px solid var(--border); }}\n  th {{ color: var(--muted); font-size: 12px; text-transform: uppercase; }}\n  .memo {{ white-space: pre-wrap; background: #f6efe4; padding: 16px; border-left: 4px solid var(--accent); border-radius: 8px; font-size: 14px; }}\n  footer {{ text-align: center; color: var(--muted); font-size: 12px; margin-top: 28px; }}\n</style>\n</head>\n<body>\n<div class="wrap">\n  <header>\n    <div class="eyebrow">{eyebrow}</div>\n    <h1>{title}</h1>\n    <p class="sub">{subtitle}</p>\n  </header>\n  <section class="kpis">{kpi_html}</section>\n  {body_html}\n  <footer>Generated with zero-dependency Python · Kai Teng (TurkeyKai) Quantitative &amp; Actuarial Portfolio</footer>\n</div>\n</body>\n</html>\n'


def build_estate_svg(comp: Dict[str, Any]) -> str:
    n = comp["naive_defer"]
    m = comp["proactive_meltdown"]
    w, h = 860, 240
    pad_l, pad_r, pad_t, pad_b = 65, 25, 24, 36
    max_v = max(max(r["rrsp_end"] + r["tfsa_end"] for r in n["schedule"]),
                max(r["rrsp_end"] + r["tfsa_end"] for r in m["schedule"])) or 1.0
    ages = [r["age"] for r in n["schedule"]]
    a0, a1 = ages[0], ages[-1]

    def pts(sched):
        out = []
        for r in sched:
            x = pad_l + ((r["age"] - a0) / max(1, a1 - a0)) * (w - pad_l - pad_r)
            y = h - pad_b - ((r["rrsp_end"] + r["tfsa_end"]) / max_v) * (h - pad_t - pad_b)
            out.append(f"{x:.1f},{y:.1f}")
        return " ".join(out)

    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" style="background:#f9f4eb;border-radius:10px">'
        f'<polyline fill="none" stroke="#9e9082" stroke-width="3" stroke-dasharray="6,4" points="{pts(n["schedule"])}"/>'
        f'<polyline fill="none" stroke="#2d6a4f" stroke-width="3" points="{pts(m["schedule"])}"/>'
        f'<line x1="{pad_l}" y1="{h-pad_b}" x2="{w-pad_r}" y2="{h-pad_b}" stroke="#cbbba7" stroke-width="1.5"/>'
        f'<text x="{pad_l+12}" y="34" font-size="12" font-weight="700" fill="#2d6a4f">Solid Forest: Proactive RRSP Meltdown Balance</text>'
        f'<text x="{pad_l+12}" y="52" font-size="12" fill="#6c6258">Dashed Taupe: Naive Defer-Until-71 Balance</text>'
        "</svg>"
    )


def render_html_report(comp: Dict[str, Any], ai_memo: Dict[str, Any]) -> str:
    n, m = comp["naive_defer"], comp["proactive_meltdown"]
    kpis = [
        ("Total Tax Saved", f"C${comp['total_tax_saved_cad']:,.0f}", "Lifetime + Terminal Estate"),
        ("Net Estate Gain", f"C${comp['net_estate_advantage_cad']:+,.0f}", "Meltdown vs Naive"),
        ("OAS Clawback (Melt/Naive)", f"C${m['lifetime_oas_clawback']:,.0f} / C${n['lifetime_oas_clawback']:,.0f}", "15% CRA recovery tax"),
        ("Ending TFSA (Melt/Naive)", f"C${m['ending_tfsa']:,.0f} / C${n['ending_tfsa']:,.0f}", "100% tax-free estate"),
    ]
    kpi_html = "".join(
        f'<div class="kpi"><div class="lbl">{a}</div><div class="val">{b}</div><div class="note">{c}</div></div>'
        for a, b, c in kpis
    )
    body = f"""
  <div class="card">
    <h2>Total Retirement Portfolio Trajectory (Age 65 to 90)</h2>
    {build_estate_svg(comp)}
  </div>
  <div class="card">
    <h2>Strategy Comparison: Naive RRSP Deferral vs Proactive RRSP Meltdown</h2>
    <table>
      <tr><th>Metric (CAD)</th><th>Naive Defer-Until-71</th><th>Proactive RRSP Meltdown</th></tr>
      <tr><td>Lifetime Income Tax</td><td>C${n['lifetime_income_tax']:,.2f}</td><td>C${m['lifetime_income_tax']:,.2f}</td></tr>
      <tr><td>Lifetime OAS Clawback</td><td>C${n['lifetime_oas_clawback']:,.2f}</td><td>C${m['lifetime_oas_clawback']:,.2f}</td></tr>
      <tr><td>Terminal Estate Tax on RRIF</td><td>C${n['terminal_estate_tax']:,.2f}</td><td>C${m['terminal_estate_tax']:,.2f}</td></tr>
      <tr><td><b>Net After-Tax Estate</b></td><td><b>C${n['net_after_tax_estate']:,.2f}</b></td><td><b>C${m['net_after_tax_estate']:,.2f}</b></td></tr>
    </table>
  </div>
  <div class="card">
    <h2>Local LM Studio Canadian Retirement Planner ({ai_memo['mode']})</h2>
    <div class="memo">{ai_memo['commentary']}</div>
  </div>
"""
    return SHELL.format(
        eyebrow="Canadian Retirement Tax · RRIF Minimums + OAS Clawback + Estate Tax",
        title="Canadian RRSP / RRIF Meltdown Drawdown Report",
        subtitle="Quantifying how proactive low-bracket RRSP withdrawals protect OAS and slash terminal Canadian estate taxes.",
        kpi_html=kpi_html,
        body_html=body,
    )
