# REE_Bioextraction_Cashflow
A Python simulation script for cashflow and economic sensitivity analysis of emerging biological extraction methods for recovering rare earth elements from various waste resources and REE-rich soils
Supplementary Material: Discounted Cash-Flow (NPV/IRR) Models for Biology-Based Rare Earth Element (REE) Extraction
1. Overview
This repository and supplementary package contain the self-contained Python simulation engine (supplementary_ree_tea_models.py) and formatted Excel output workbook (Supplementary_REE_TEA_Models.xlsx) supporting Section 5 and Figures 5–10 of the review article "Review of Rare Earth Elements Supply Chain Sustainability Issues and Emerging Biology-based Extraction Technologies."
The models evaluate scoping-level discounted cash flows, net present value (NPV at a 10% discount rate), and Internal rate of return (IRR, benchmarked against a 15% commercial investment hurdle rate) across three emerging biological REE recovery pathways:
1.	Nanocellulose Sponge Bio-Adsorption (run_nanocellulose_case, Section 5.1, Table 3, Figure 5)
2.	Integrated Phytomining and Fast Pyrolysis (run_phytomining_case, Section 5.2, Table 4, Figures 6–8)
3.	Closed-Tank Microbial Bioleaching Bioreactors (run_microbial_case, Section 5.3, Table 5, Figures 9–10)
2. Basis of Valuation and Product Boundaries
All three models report recovered metal quantities and revenues on a separated rare earth oxide (REO) equivalent basis using a baseline net realized basket price of US$85/kg REO. Because each biological extraction circuit yields an intermediate mixed rare earth carbonate/oxide (MREC/MREO) concentrate rather than separated high-purity individual oxides, this baseline incorporates a 20–35% toll-refining and separation payability discount relative to separated magnet-oxide market benchmarks. Moreover, sensitivity multipliers (0.70x to 1.30x, corresponding to US$59.5–110.5/kg REO) capture variations in feedstock LREE/MREE/HREE composition.
3. File Contents
   
(A) The supplementary_ree_tea_models.py is a standalone Python 3 script implementing the mass-balance equations, annual after-tax cash-flow vectors (incorporating a 21% corporate tax rate and initial Year-0 capital expenditure), polynomial-root IRR solver (solve_irr), and multi-dimensional sensitivity sweeps.

(B) The Supplementary_REE_TEA_Models.xlsx is an auto-generated five-tab spreadsheet  from the Python script containing worksheets:
  •	1_Inputs_and_Sources: Complete inventory of baseline technical and financial parameters alongside literature sources and engineering justifications.

  •	2_Base_Case_Summary: Reproducible annual mass yields, biocrude co-product credits, operating expenditures, after-tax cash flows, NPVs (10%), and IRRs (%) for nominal and hurdle-rate scenarios across all three technologies.

  •	3_Fig5_Nanocellulose_IRR: Two-dimensional IRR sensitivity matrix across influent REE concentrations (5–75 ppm) and REO basket prices (US$59.5–110.5/kg) at baseline CapEx (US$4.50M).

  •	4_Fig6_Phytomining_IRR: Two-dimensional IRR sensitivity matrix across plant dry-tissue REE grades (1,000–5,000 ppm) and REO basket prices at baseline CapEx (US$4.50M) and US$75/barrel biocrude credit.

  •	5_Fig9_Microbial_IRR: Two-dimensional IRR sensitivity matrix across total bio-accessible REE feed grades (5–75 ppm) and REO basket prices at baseline CapEx (US$4.20M), incorporating a 40% Year-1 microbial startup output factor.

5. Software Requirements and Execution
The script requires Python 3.8+ and standard scientific libraries (numpy, pandas, and openpyxl). No proprietary financial packages are required. To reproduce all base-case metrics and regenerate the Excel workbook locally, run:

bash

pip install numpy pandas openpyxl

python supplementary_ree_tea_models.py

Users may modify any dictionary entry in NC_CONFIG, PHYTO_CONFIG, or MICROBIAL_CONFIG—or pass custom arguments (price_mod, capex_mod, oil_price, lifespan, elec_rate, nutrient_rate) into the model functions—to evaluate joint parameter sensitivities and threshold shifts.
