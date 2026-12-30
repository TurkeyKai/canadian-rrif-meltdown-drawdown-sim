"""CLI entrypoint for Canadian RRIF Meltdown Drawdown Simulator."""

from __future__ import annotations

import argparse
import os
from rrif_meltdown.engine import compare_rrif_strategies
from rrif_meltdown.lm_studio import DEFAULT_LM_STUDIO_URL, DEFAULT_MODEL, query_lm_studio
from rrif_meltdown.report import render_html_report


def build_offline_memo(comp: dict) -> str:
    n, m = comp["naive_defer"], comp["proactive_meltdown"]
    return (
        f"[Deterministic Canadian RRIF Meltdown Plan]\n"
        f"1. Proactive RRSP Meltdown reduces combined lifetime + terminal estate taxes by C${comp['total_tax_saved_cad']:,.0f} "
        f"and increases net after-tax estate value by C${comp['net_estate_advantage_cad']:+,.0f}.\n"
        f"2. By capping annual taxable income just below the OAS clawback threshold ($93,454), OAS clawback drops from "
        f"C${n['lifetime_oas_clawback']:,.0f} to C${m['lifetime_oas_clawback']:,.0f}.\n"
        f"3. Keep TFSA invested for last-resort spending so remaining wealth passes 100% tax-free (C${m['ending_tfsa']:,.0f})."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Canadian RRSP/RRIF Meltdown & OAS Clawback Simulator")
    parser.add_argument("--rrsp", type=float, default=850000.0)
    parser.add_argument("--tfsa", type=float, default=180000.0)
    parser.add_argument("--spending", type=float, default=72000.0)
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", default=DEFAULT_LM_STUDIO_URL)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--out-html", default="docs/sample_report.html")
    args = parser.parse_args()

    comp = compare_rrif_strategies(rrsp_start=args.rrsp, tfsa_start=args.tfsa, target_after_tax=args.spending)
    fallback = build_offline_memo(comp)
    if args.lm_studio:
        ai_memo = query_lm_studio(
            system_prompt="You are a Canadian retirement planner explaining RRSP meltdown, RRIF minimums, and OAS clawback avoidance.",
            user_prompt=f"Summarize the tax savings and estate impact in 3 clear bullets: {comp['total_tax_saved_cad']} saved, estate advantage {comp['net_estate_advantage_cad']}.",
            fallback_text=fallback,
            base_url=args.lm_studio_url,
            model=args.model,
        )
    else:
        ai_memo = {"mode": "offline_deterministic", "commentary": fallback}

    os.makedirs(os.path.dirname(args.out_html) or ".", exist_ok=True)
    with open(args.out_html, "w", encoding="utf-8") as f:
        f.write(render_html_report(comp, ai_memo))
    print(f"RRIF Meltdown complete: TaxSaved=C${comp['total_tax_saved_cad']:,.0f}, EstateGain=C${comp['net_estate_advantage_cad']:+,.0f}")


if __name__ == "__main__":
    main()
