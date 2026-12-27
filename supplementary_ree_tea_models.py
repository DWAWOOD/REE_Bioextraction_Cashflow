"""
This self-contained Python simulation script and the Excel output workbook  it generates
support Section 5 and Figures 5–10 of the review article by David A. Wood (2027):
"Review of Rare Earth Elements Supply Chain Sustainability Issues and Emerging
Biology-based Extraction Technologies."
"""
import numpy as np
import pandas as pd

def solve_irr(cash_flows):
    """Computes Internal Rate of Return (%) from a cash flow vector [-CapEx, CF_1, ..., CF_n]."""
    if len(cash_flows) < 2 or cash_flows[0] >= 0:
        return np.nan
    if sum(cash_flows[1:]) <= 0:
        return np.nan
    roots = np.roots(cash_flows[::-1])
    real_roots = roots[np.isreal(roots)].real
    valid_roots = real_roots[real_roots > 0]
    if len(valid_roots) == 0:
        return np.nan
    # Select root closest to x = 1.0 (r = 0%) to avoid spurious high-frequency roots
    best_x = valid_roots[np.argmin(np.abs(valid_roots - 1.0))]
    irr_pct = ((1.0 / best_x) - 1.0) * 100.0
    return irr_pct if -99.0 < irr_pct < 500.0 else np.nan


def solve_npv(cash_flows, discount_rate=0.10):
    """Computes Net Present Value (US$) at a given discount rate."""
    return sum(cf / ((1.0 + discount_rate) ** t) for t, cf in enumerate(cash_flows))


# ==============================================================================
# MODEL 1: NANOCELLULOSE SPONGE ADSORPTION (Section 5.1, Table 3, Fig. 5)
# ==============================================================================
NC_CONFIG = {
    "wastewater_annual_m3": 500000.0,
    "sponge_efficiency": 0.90,
    "working_capacity_g_per_kg": 50.0,
    "permanent_inventory_kg": 2000.0,
    "liquid_to_solid_ratio_L_per_kg": 10.0,
    "media_lifespan_cycles": 250.0,
    "capex_usd": 4500000.0,
    "fixed_opex_usd": 350000.0,
    "acid_cost_usd_per_L": 0.15,
    "media_replacement_cost_usd_per_kg": 45.0,
    "ree_basket_price_usd_per_kg": 85.0,
    "project_lifespan_years": 10,
    "tax_rate": 0.21,
}


def run_nanocellulose_case(ppm, price_mod=1.0, capex_mod=1.0, cfg=NC_CONFIG):
    annual_mass_kg = cfg["wastewater_annual_m3"] * (ppm * 1e-3) * cfg["sponge_efficiency"]
    sorbent_throughput_kg = (annual_mass_kg * 1000.0) / cfg["working_capacity_g_per_kg"]
    annual_acid_L = sorbent_throughput_kg * cfg["liquid_to_solid_ratio_L_per_kg"]
    annual_acid_cost = annual_acid_L * cfg["acid_cost_usd_per_L"]

    cycles_run = sorbent_throughput_kg / cfg["permanent_inventory_kg"]
    media_consumed_kg = (cycles_run / cfg["media_lifespan_cycles"]) * cfg["permanent_inventory_kg"]
    annual_media_cost = media_consumed_kg * cfg["media_replacement_cost_usd_per_kg"]

    gross_revenue = annual_mass_kg * (cfg["ree_basket_price_usd_per_kg"] * price_mod)
    total_opex = cfg["fixed_opex_usd"] + annual_acid_cost + annual_media_cost
    net_profit = gross_revenue - total_opex
    annual_cf = net_profit * (1.0 - cfg["tax_rate"]) if net_profit > 0 else net_profit

    capex = cfg["capex_usd"] * capex_mod
    cfs = [-capex] + [annual_cf] * cfg["project_lifespan_years"]
    return {
        "recovered_ree_kg_yr": annual_mass_kg,
        "gross_revenue_usd_yr": gross_revenue,
        "total_opex_usd_yr": total_opex,
        "after_tax_cf_usd_yr": annual_cf,
        "npv_10pct_usd": solve_npv(cfs, 0.10),
        "irr_pct": solve_irr(cfs),
    }


# ==============================================================================
# MODEL 2: PHYTOMINING + FAST PYROLYSIS (Section 5.2, Table 4, Figs. 6-8)
# ==============================================================================
PHYTO_CONFIG = {
    "annual_harvest_mass_dry_tonnes": 10000.0,
    "biomass_yield_t_per_ha_yr": 15.0,
    "ash_leaching_recovery": 0.85,
    "bio_crude_yield_wt_pct": 0.25,
    "barrel_weight_tonnes": 0.136,
    "capex_usd": 4500000.0,
    "fixed_opex_usd": 400000.0,
    "variable_processing_usd_per_t": 35.0,
    "biocrude_price_usd_per_bbl": 75.0,
    "ree_basket_price_usd_per_kg": 85.0,
    "project_lifespan_years": 15,
    "tax_rate": 0.21,
}


def run_phytomining_case(
    tissue_ppm, price_mod=1.0, capex_mod=1.0, oil_price=75.0, lifespan=15, cfg=PHYTO_CONFIG
):
    raw_ree_kg = cfg["annual_harvest_mass_dry_tonnes"] * (tissue_ppm / 1000.0)
    recovered_ree_kg = raw_ree_kg * cfg["ash_leaching_recovery"]
    ree_revenue = recovered_ree_kg * (cfg["ree_basket_price_usd_per_kg"] * price_mod)

    biocrude_tonnes = cfg["annual_harvest_mass_dry_tonnes"] * cfg["bio_crude_yield_wt_pct"]
    biocrude_bbl = biocrude_tonnes / cfg["barrel_weight_tonnes"]
    biocrude_revenue = biocrude_bbl * oil_price

    total_opex = cfg["fixed_opex_usd"] + (
        cfg["annual_harvest_mass_dry_tonnes"] * cfg["variable_processing_usd_per_t"]
    )
    gross_revenue = ree_revenue + biocrude_revenue
    net_profit = gross_revenue - total_opex
    annual_cf = net_profit * (1.0 - cfg["tax_rate"]) if net_profit > 0 else net_profit

    capex = cfg["capex_usd"] * capex_mod
    cfs = [-capex] + [annual_cf] * lifespan
    return {
        "recovered_ree_kg_yr": recovered_ree_kg,
        "biocrude_bbl_yr": biocrude_bbl,
        "gross_revenue_usd_yr": gross_revenue,
        "total_opex_usd_yr": total_opex,
        "after_tax_cf_usd_yr": annual_cf,
        "npv_10pct_usd": solve_npv(cfs, 0.10),
        "irr_pct": solve_irr(cfs),
    }


# ==============================================================================
# MODEL 3: MICROBIAL BIOLEACHING BIOREACTOR (Section 5.3, Table 5, Figs. 9-10)
# ==============================================================================
MICROBIAL_CONFIG = {
    "wastewater_annual_m3": 500000.0,
    "overall_recovery_efficiency": 0.75,
    "year1_output_factor": 0.40,
    "energy_intensity_kwh_per_m3": 4.5,
    "capex_usd": 4200000.0,
    "fixed_opex_usd": 250000.0,
    "electricity_usd_per_kwh": 0.10,
    "nutrient_usd_per_m3": 0.45,
    "downstream_recovery_usd_per_m3": 0.60,
    "ree_basket_price_usd_per_kg": 85.0,
    "project_lifespan_years": 10,
    "tax_rate": 0.21,
}


def run_microbial_case(
    ppm,
    price_mod=1.0,
    capex_mod=1.0,
    elec_rate=0.10,
    nutrient_rate=0.45,
    cfg=MICROBIAL_CONFIG,
):
    vol = cfg["wastewater_annual_m3"]
    annual_mass_kg = vol * (ppm * 1e-3) * cfg["overall_recovery_efficiency"]

    energy_cost = vol * cfg["energy_intensity_kwh_per_m3"] * elec_rate
    nutrient_cost = vol * nutrient_rate
    downstream_cost = vol * cfg["downstream_recovery_usd_per_m3"]
    total_opex = cfg["fixed_opex_usd"] + energy_cost + nutrient_cost + downstream_cost

    capex = cfg["capex_usd"] * capex_mod
    cfs = [-capex]
    for yr in range(1, cfg["project_lifespan_years"] + 1):
        yr_mass = annual_mass_kg * (cfg["year1_output_factor"] if yr == 1 else 1.0)
        yr_rev = yr_mass * (cfg["ree_basket_price_usd_per_kg"] * price_mod)
        net_profit = yr_rev - total_opex
        yr_cf = net_profit * (1.0 - cfg["tax_rate"]) if net_profit > 0 else net_profit
        cfs.append(yr_cf)

    return {
        "recovered_ree_kg_yr_steady": annual_mass_kg,
        "total_opex_usd_yr": total_opex,
        "after_tax_cf_yr1_usd": cfs[1],
        "after_tax_cf_steady_usd": cfs[2],
        "npv_10pct_usd": solve_npv(cfs, 0.10),
        "irr_pct": solve_irr(cfs),
    }


# ==============================================================================
# EXPORT REPRODUCIBLE WORKBOOK WITH INPUT JUSTIFICATIONS
# ==============================================================================
if __name__ == "__main__":
    # 1. Input Parameter & Source Justification Ledger
    sources_data = [
        ("Nanocellulose", "Annual wastewater throughput", "500,000 m3/yr (~63 m3/h)", "Industrial leachate / blended RO concentrate benchmark (Hagglund & Duranceau, 2024)"),
        ("Nanocellulose", "Column REE recovery efficiency", "90%", "Bench/pilot AHCNC & functionalized CNC performance (Wamea et al., 2022; Mohan et al., 2026)"),
        ("Nanocellulose", "Working adsorption capacity", "50 g REE / kg sorbent", "De-rated from pristine ~220-264 mg/g to account for Fe3+/Ca2+/Na+ site competition"),
        ("Nanocellulose", "Sorbent media lifespan", "250 cycles", "Target durability for cross-linked / silk-elastin fibrous nanocellulose beds (Pegoraro et al., 2025; Jung et al., 2024)"),
        ("Nanocellulose", "Baseline CapEx", "US$4,500,000", "Modular packed-bed columns, pumps, acid stripping & MREC precipitation circuit"),
        ("Phytomining", "Biomass yield & plant capacity", "15 t/ha/yr; 10,000 t/yr (667 ha)", "Managed perennial grass / fern tailings trials (Richardson et al., 2025; Xu et al., 2026)"),
        ("Phytomining", "Baseline REE tissue grade", "1,500 ppm dry biomass", "Conservative field-achievable grade on weathered tailings (Dinh et al., 2022; Huang et al., 2026)"),
        ("Phytomining", "Ash leaching REE recovery", "85%", "Acid dissolution & MREC/MREO precipitation from pyrolyzed bio-ash (Rabbani et al., 2026)"),
        ("Phytomining", "Fast pyrolysis biocrude yield & credit", "25 wt% (18,382 bbl/yr); US$75/bbl", "Energy-adjusted value relative to heavy fuel oil after upgrading discount"),
        ("Phytomining", "Baseline CapEx & OpEx", "US$4.50M CapEx; US$400k fixed + US$35/t", "Farm-gate fast pyrolysis retort, ash leaching unit, and 667 ha agronomic management"),
        ("Microbial", "Wastewater/slurry throughput", "500,000 m3/yr", "Comparable volumetric basis to nanocellulose AMD/coal-drainage treatment"),
        ("Microbial", "Overall plant REE recovery", "75%", "Combined ~85-90% bioleaching of ochre/AMD feed and ~85-90% downstream IX/oxalate recovery (Vietmeier et al., 2026)"),
        ("Microbial", "Baseline CapEx & OpEx floor", "US$4.20M CapEx; US$1.00M/yr OpEx", "Closed stirred bioreactors + $400k containment liners; $225k power + $225k nutrients + $300k downstream + $250k fixed"),
        ("All Models", "Net realized REO basket price", "US$85/kg REO (0.70x-1.30x sweep)", "Payable MREC/MREO intermediate price reflecting 20-35% toll-refining discount off 2026-2027 NdPr benchmarks (Stockhead, 2026)"),
    ]
    df_sources = pd.DataFrame(sources_data, columns=["Model", "Parameter", "Baseline Value", "Source / Justification"])

    # 2. Base Case Summary
    base_summary = pd.DataFrame([
        {"Model": "Nanocellulose (50 ppm influent)", **run_nanocellulose_case(50)},
        {"Model": "Nanocellulose (65 ppm hurdle case)", **run_nanocellulose_case(65)},
        {"Model": "Phytomining (1,000 ppm, $75/bbl)", **run_phytomining_case(1000, oil_price=75.0)},
        {"Model": "Phytomining (1,500 ppm baseline, $75/bbl)", **run_phytomining_case(1500, oil_price=75.0)},
        {"Model": "Microbial Bioleaching (50 ppm influent)", **run_microbial_case(50)},
        {"Model": "Microbial Bioleaching (65 ppm influent)", **run_microbial_case(65)},
    ])

    # 3. Sensitivity Matrices (Figs. 5, 6, and 9 Base CapEx)
    ppms = [5, 15, 25, 35, 50, 65, 75]
    p_mods = [0.70, 0.85, 1.00, 1.15, 1.30]
    p_cols = [f"Price x{m:.2f} (${85*m:.1f}/kg)" for m in p_mods]

    df_fig5 = pd.DataFrame(
        [[round(run_nanocellulose_case(p, m)["irr_pct"], 1) for m in p_mods] for p in ppms],
        index=[f"{p} ppm" for p in ppms],
        columns=p_cols,
    )
    phyto_ppms = list(range(1000, 5500, 500))
    df_fig6 = pd.DataFrame(
        [[round(run_phytomining_case(p, m)["irr_pct"], 1) for m in p_mods] for p in phyto_ppms],
        index=[f"{p} ppm" for p in phyto_ppms],
        columns=p_cols,
    )
    df_fig9 = pd.DataFrame(
        [[round(run_microbial_case(p, m)["irr_pct"], 1) for m in p_mods] for p in ppms],
        index=[f"{p} ppm" for p in ppms],
        columns=p_cols,
    )

    out_file = "Supplementary_REE_TEA_Models.xlsx"
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    out_file = "Supplementary_REE_TEA_Models.xlsx"
    with pd.ExcelWriter(out_file, engine="openpyxl") as writer:
        df_sources.to_excel(writer, sheet_name="1_Inputs_and_Sources", index=False)
        base_summary.to_excel(writer, sheet_name="2_Base_Case_Summary", index=False)
        df_fig5.to_excel(writer, sheet_name="3_Fig5_Nanocellulose_IRR")
        df_fig6.to_excel(writer, sheet_name="4_Fig6_Phytomining_IRR")
        df_fig9.to_excel(writer, sheet_name="5_Fig9_Microbial_IRR")

        # Format every sheet: wrap first row text, style header, and auto-widen columns
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
        header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
        body_align = Alignment(vertical="center", wrap_text=True)

        for sheet_name, ws in writer.sheets.items():
            ws.row_dimensions[1].height = 32  # Extra height for wrapped headers
            for col_idx, col_cells in enumerate(ws.columns, start=1):
                col_letter = get_column_letter(col_idx)
                max_length = 0
                for row_idx, cell in enumerate(col_cells, start=1):
                    val_str = str(cell.value) if cell.value is not None else ""
                    if row_idx == 1:
                        cell.font = header_font
                        cell.fill = header_fill
                        cell.alignment = header_align
                        # Measure longest word/segment for wrapped headers
                        header_len = min(max(len(val_str) * 0.75, 14), 35)
                        max_length = max(max_length, header_len)
                    else:
                        cell.alignment = body_align
                        if isinstance(cell.value, float):
                            cell.number_format = "#,##0.00"
                        max_length = max(max_length, min(len(val_str), 55))

                ws.column_dimensions[col_letter].width = max_length + 4

    print(f"Successfully generated formatted workbook: {out_file}")
