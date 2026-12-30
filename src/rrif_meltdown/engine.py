"""Zero-dependency Canadian Retirement RRSP/RRIF Meltdown & OAS Clawback Drawdown Simulator.

Compares two real-world Canadian retirement decumulation strategies from age 65 to 90:
1. Naive Deferral: Spend TFSA first, defer RRSP until mandatory age-71 RRIF conversion (causing large OAS clawbacks & terminal estate tax).
2. Proactive RRSP Meltdown: Smoothly draw RRSP/RRIF early (ages 65-71) up to the OAS clawback / low marginal bracket ceiling,
   preserving tax-free TFSA compounding and minimizing lifetime CRA taxes + terminal estate tax!
"""

from __future__ import annotations

from typing import Any, Dict, List


# Simplified 2026 Federal + Ontario combined progressive tax brackets (CAD)
ON_COMBINED_BRACKETS = [
    (53_891.0, 0.2005),
    (57_375.0, 0.2415),
    (107_785.0, 0.2965),
    (114_750.0, 0.3148),
    (150_000.0, 0.4341),
    (177_882.0, 0.4497),
    (220_000.0, 0.4829),
    (253_414.0, 0.4985),
    (1e12, 0.5353),
]
OAS_CLAWBACK_THRESHOLD = 93_454.0


def rrif_minimum_factor(age: int) -> float:
    """CRA prescribed RRIF minimum withdrawal factor by age (71+)."""
    if age < 71:
        return 0.0
    table = {
        71: 0.0528, 72: 0.0540, 73: 0.0553, 74: 0.0567, 75: 0.0582,
        76: 0.0598, 77: 0.0617, 78: 0.0636, 79: 0.0658, 80: 0.0682,
        81: 0.0708, 82: 0.0738, 83: 0.0771, 84: 0.0808, 85: 0.0851,
        86: 0.0899, 87: 0.0955, 88: 0.1021, 89: 0.1099, 90: 0.1192,
    }
    if age in table:
        return table[age]
    return min(0.20, 0.1192 + (age - 90) * 0.016)


def ontario_income_tax(taxable_income: float, oas_gross: float = 8800.0) -> Dict[str, float]:
    """Compute combined Federal+Ontario income tax + 15% OAS Recovery Tax (clawback)."""
    inc = max(0.0, taxable_income)
    tax = 0.0
    prev = 0.0
    for cap, rate in ON_COMBINED_BRACKETS:
        if inc <= prev:
            break
        tax += (min(inc, cap) - prev) * rate
        prev = cap
    # Basic Personal Amount non-refundable credit (~$3,150 combined)
    tax = max(0.0, tax - 3150.0)
    clawback = min(oas_gross, max(0.0, inc - OAS_CLAWBACK_THRESHOLD) * 0.15)
    return {
        "income_tax": round(tax, 2),
        "oas_clawback": round(clawback, 2),
        "total_tax_and_clawback": round(tax + clawback, 2),
    }


def simulate_strategy(
    strategy: str,
    rrsp_start: float = 850_000.0,
    tfsa_start: float = 180_000.0,
    target_after_tax: float = 72_000.0,
    cpp_annual: float = 16_500.0,
    oas_annual: float = 8_800.0,
    annual_return: float = 0.05,
    start_age: int = 65,
    end_age: int = 90,
) -> Dict[str, Any]:
    if strategy not in ("naive_defer", "meltdown"):
        raise ValueError("strategy must be 'naive_defer' or 'meltdown'")

    rrsp = rrsp_start
    tfsa = tfsa_start
    total_tax_paid = 0.0
    total_clawback = 0.0
    rows: List[Dict[str, float]] = []

    for age in range(start_age, end_age + 1):
        rrif_min = rrsp * rrif_minimum_factor(age)
        base_taxable = cpp_annual + oas_annual

        if strategy == "naive_defer":
            # Draw minimum RRIF; cover rest from TFSA first, then RRSP only if TFSA exhausted
            rrsp_draw = min(rrsp, rrif_min)
            tax_info = ontario_income_tax(base_taxable + rrsp_draw, oas_annual)
            net_from_taxable = base_taxable + rrsp_draw - tax_info["total_tax_and_clawback"]
            shortfall = max(0.0, target_after_tax - net_from_taxable)
            tfsa_draw = min(tfsa, shortfall)
            rem = shortfall - tfsa_draw
            if rem > 0 and rrsp > rrsp_draw:
                # Gross up extra RRSP draw iteratively (reverse-tax solver)
                extra = rem / 0.68
                for _ in range(5):
                    ti = ontario_income_tax(base_taxable + rrsp_draw + extra, oas_annual)
                    net_tot = base_taxable + rrsp_draw + extra - ti["total_tax_and_clawback"] + tfsa_draw
                    extra += (target_after_tax - net_tot) / 0.68
                rrsp_draw = min(rrsp, rrsp_draw + max(0.0, extra))
        else:
            # Proactive Meltdown: draw RRSP smoothly up to OAS threshold ($92k taxable cap) to fill low brackets!
            cap_draw = max(rrif_min, OAS_CLAWBACK_THRESHOLD - 1500.0 - base_taxable)
            rrsp_draw = min(rrsp, max(rrif_min, cap_draw))
            tax_info = ontario_income_tax(base_taxable + rrsp_draw, oas_annual)
            net_from_taxable = base_taxable + rrsp_draw - tax_info["total_tax_and_clawback"]
            if net_from_taxable >= target_after_tax:
                # Any surplus above spending goes right back into tax-free TFSA growth (capped at $7k/yr room)
                surplus = min(7000.0, net_from_taxable - target_after_tax)
                tfsa_draw = -surplus
            else:
                tfsa_draw = min(tfsa, target_after_tax - net_from_taxable)

        tax_final = ontario_income_tax(base_taxable + rrsp_draw, oas_annual)
        total_tax_paid += tax_final["income_tax"]
        total_clawback += tax_final["oas_clawback"]

        rrsp = max(0.0, (rrsp - rrsp_draw) * (1.0 + annual_return))
        tfsa = max(0.0, (tfsa - tfsa_draw) * (1.0 + annual_return))
        rows.append({
            "age": age,
            "rrsp_draw": round(rrsp_draw, 2),
            "tfsa_draw": round(tfsa_draw, 2),
            "tax_paid": tax_final["income_tax"],
            "oas_clawback": tax_final["oas_clawback"],
            "rrsp_end": round(rrsp, 2),
            "tfsa_end": round(tfsa, 2),
        })

    # Terminal estate tax on deemed disposition of remaining RRSP/RRIF at death (age end_age)
    terminal_tax = ontario_income_tax(rrsp, 0.0)["income_tax"]
    net_estate = (rrsp - terminal_tax) + tfsa
    return {
        "strategy": strategy,
        "lifetime_income_tax": round(total_tax_paid, 2),
        "lifetime_oas_clawback": round(total_clawback, 2),
        "terminal_estate_tax": round(terminal_tax, 2),
        "total_lifetime_and_estate_tax": round(total_tax_paid + total_clawback + terminal_tax, 2),
        "ending_rrsp": round(rrsp, 2),
        "ending_tfsa": round(tfsa, 2),
        "net_after_tax_estate": round(net_estate, 2),
        "schedule": rows,
    }


def compare_rrif_strategies(**kwargs: Any) -> Dict[str, Any]:
    naive = simulate_strategy("naive_defer", **kwargs)
    melt = simulate_strategy("meltdown", **kwargs)
    tax_saved = naive["total_lifetime_and_estate_tax"] - melt["total_lifetime_and_estate_tax"]
    estate_gain = melt["net_after_tax_estate"] - naive["net_after_tax_estate"]
    return {
        "naive_defer": naive,
        "proactive_meltdown": melt,
        "total_tax_saved_cad": round(tax_saved, 2),
        "net_estate_advantage_cad": round(estate_gain, 2),
    }
