# PeerJ table sources (separate files: Table 1.docx, Table 2.docx, Table 3.docx)

(main display items, rendered as editable entities)

- **Table 1** DRG-axis meta-analysis core signature summary.
  - (a) Inputs and core: 5 independent studies / 6 contrasts; 16,552 genes tested; 6,558 at meta_FDR < 0.05; core = 2,750 (meta_FDR < 0.05 and consistency ≥ 0.8). Random-effects sensitivity (DerSimonian–Laird; median τ² = 0.266, median I² = 41.8%): core = 508 (18.5% of the fixed-effect core). Collapse-sensitivity (5 inputs): core 3,582, retained 2,502/2,750 = 91.0%. Bulk-only sensitivity (4 bulk studies, translatome excluded; same union-K≥3 definition as primary): core 2,512; overlap with the primary core 1,737/2,750 = 63.2% under the bulk core's consistency ≥ 0.8 gate (1,322 pure 4/4, 415 K = 3 only), rising to 2,454/2,750 = 89.2% under the threshold-relaxed ≥3/4 gate; of the 2,750 primary-core genes, 200 lack any bulk-study support (154 present-but-non-significant in the four-bulk file plus 46 absent from it), and 296 fall outside even the relaxed overlap, so gene-level membership is threshold-sensitive while the coordinated programme is robust.
  - (b) SCN-channel per-contrast directions. Each cell gives the direction, the per-contrast log₂ fold-change, and the per-contrast Z-statistic in parentheses; the Z is a standardised effect that scales with sample size and is not a fold-change. Bulk meta_Z and meta_FDR are from the four bulk contrasts.

| Gene | GSE267799 (incision) | GSE212311 (CCI) | GSE278227 (CCI) | GSE241361 (SNI) | GSE265957 D4 / D63 (translatome) | Bulk meta_Z | Bulk meta_FDR |
|---|---|---|---|---|---|---|---|
| SCN9A | UP +0.61 (Z +1.22) | DN −0.07 (Z −0.72) | DN −0.29 (Z −4.46) | DN −2.71 (Z −1.02) | DN / DN | −2.92 | 0.011 |
| SCN10A | UP +0.99 (Z +1.11) | DN −0.12 (Z −0.58) | DN −0.57 (Z −4.54) | DN −3.08 (Z −1.11) | DN / DN | −3.03 | 0.008 |
| SCN11A | UP +0.90 (Z +1.02) | DN −0.09 (Z −1.36) | DN −0.64 (Z −4.61) | DN −0.56 (Z −1.21) | DN / DN | −3.41 | 0.003 |
| SCN8A | UP +0.99 (Z +1.23) | DN −0.39 (Z −2.63) | DN −0.75 (Z −6.73) | DN −0.30 (Z −0.71) | DN / DN | −4.92 | 1.0e-5 |

  - Source: `results/tables/META_DRG_axis_stouffer.csv` (six-input primary); `META_bulkonly_meta.csv` (per-gene four-bulk Stouffer meta_Z/meta_FDR, this is the 4-bulk study Stouffer analysis, not the 6-contrast primary); `META_bulkonly_sensitivity_summary.json` (bulk-only gene-set and sensitivity summary). The Bulk meta_Z/meta_FDR columns in Table 1b are taken from the four-bulk Stouffer meta, not the six-contrast primary.

- **Table 2** 35 hub genes: dual-ML consensus, meta-core membership and per-method importance.

  | Hub | Methods (n/3) | In meta core | LASSO freq | RF Gini | SHAP |abs| |
|---|---|---|---|---|---|
| SPRR1A | 3 | Yes | 0.96 | 0.033 | 1.043 |
| ATF3 | 3 | Yes | 0.85 | 0.024 | 0.145 |
| CDHR5 | 3 | Yes | 0.79 | 0.012 | 0.319 |
| GALNS | 3 | Yes | 0.78 | 0.005 | 0.045 |
| TFE3 | 3 | Yes | 0.62 | 0.023 | 0.204 |
| MEGF11 | 2 | Yes | 0.71 | 0.001 | 0.034 |
| PTPN23 | 2 | No | 0.50 | 0.015 | 0.092 |
| SLC2A1 | 2 | Yes | 0.41 | 0.008 | 0.078 |
| CCDC160 | 2 | Yes | 0.39 | 0.008 | 0.034 |
| SRRM4 | 2 | Yes | 0.38 | 0.016 | 0.080 |
| VIP | 2 | Yes | 0.26 | 0.004 | 0.000 |
| WDR81 | 2 | No | 0.25 | 0.010 | 0.044 |
| ANKRD1 | 2 | No | 0.17 | 0.003 | 0.008 |
| ECEL1 | 2 | No | 0.17 | 0.016 | 0.129 |
| LNP1 | 2 | Yes | 0.17 | 0.004 | 0.013 |
| ITPKC | 2 | Yes | 0.11 | 0.005 | 0.021 |
| TNIK | 2 | Yes | 0.11 | 0.011 | 0.049 |
| ANKRD13B | 2 | No | 0.08 | 0.007 | 0.014 |
| CTTN | 2 | No | 0.07 | 0.003 | 0.022 |
| FLRT3 | 2 | Yes | 0.07 | 0.016 | 0.120 |
| CHL1 | 2 | Yes | 0.06 | 0.020 | 0.120 |
| AXL | 2 | Yes | 0.05 | 0.006 | 0.128 |
| FLNC | 2 | Yes | 0.04 | 0.020 | 0.340 |
| RNF19B | 2 | Yes | 0.03 | 0.019 | 0.536 |
| AGRN | 2 | No | 0.02 | 0.004 | 0.053 |
| CRISP3 | 2 | Yes | 0.02 | 0.006 | 0.028 |
| REG3B | 2 | No | 0.02 | 0.003 | 0.000 |
| SERPINE1 | 2 | Yes | 0.02 | 0.006 | 0.000 |
| TNS3 | 2 | Yes | 0.02 | 0.003 | 0.000 |
| MAPK14 | 2 | Yes | 0.01 | 0.013 | 0.058 |
| ACVR1 | 2 | Yes | 0.00 | 0.004 | 0.000 |
| NPY | 2 | Yes | 0.00 | 0.007 | 0.000 |
| RUBCN | 2 | No | 0.00 | 0.003 | 0.000 |
| VASH2 | 2 | Yes | 0.00 | 0.012 | 0.105 |
| WBP1L | 2 | Yes | 0.00 | 0.005 | 0.025 |

  *Note.* Methods = number of the three selectors (LASSO, Random Forest, XGBoost) that nominated the hub; a hub required ≥2/3 agreement. LASSO freq = resampling selection frequency (B = 100); RF Gini and SHAP |abs| are the mean-decrease-Gini and mean |SHAP| importance. In meta core = the `in_meta_core` boolean (True/False) in `P3_hub_genes.csv`, i.e., whether the gene passed the meta_FDR < 0.05 and consistency ≥ 0.8 core gate (the build script renders this column as Yes/No). Bootstrap stability (B = 200): 2/35 hubs reached ≥0.9 resampling stability (SPRR1A 1.00, ATF3 0.94; per-gene recovery 14.0%–100.0%); the docking target set recovered a mean of 8.70 (median 9) of the 17 dock-eligible hubs per resample (P(≥3 of 17) = 1.000). Source: `results/tables/P3_hub_genes.csv`, `P3_hub_bootstrap.csv`.

- **Table 3** Full-library docking result.
  - (3a) Ten-target biological-plausibility table (meta_Z, meta_FDR, consistency, FDR_RE, n_holo_PDB, known link), split into Panel A (seven biological candidates) and Panel B (three accessibility/negative controls), reported here as the authoritative table for the Results "Drug repurposing" section.

*Panel A: biological candidates (n = 7)*

| Target | meta_Z | meta_FDR | consistency | FDR_RE | n_holo_PDB | Known biological/pharmacological link |
|---|---|---|---|---|---|---|
| ADRA2A | 4.45 | 8.35e-5 | 0.83 | 0.255 | 14 | α²A adrenergic receptor; established analgesic pharmacology (descending noradrenergic and peripheral/DRG α2A components); the present signal is DRG-level and does not itself establish a descending mechanism |
| MAPK14 | 5.12 | 5.39e-6 | 0.83 | 0.616 | 25 | p38 MAPK; canonical inflammatory-pain kinase |
| AXL | 6.14 | 4.04e-8 | 1.00 | 0.098 | 4 | Microglial receptor tyrosine kinase; glial pain signalling |
| TNIK | 8.00 | 8.59e-13 | 0.83 | 0.034 | 10 | TGF-β/WNK kinase (no analgesic link) |
| ACVR1 | 6.95 | 5.42e-10 | 1.00 | 0.249 | 25 | ALK2 BMP receptor (no analgesic link) |
| SERPINE1 | 6.92 | 6.34e-10 | 1.00 | 0.087 | 16 | PAI-1, plasminogen system (neuroimmune) |
| SLC2A1 | 5.59 | 6.57e-7 | 0.83 | 0.360 | 5 | Glucose transporter; emerging DRG-metabolic evidence (no analgesic link) |

*Panel B: accessibility / negative controls (n = 3; included only because a ligand-anchored holo PDB made them dockable)*

| Target | meta_Z | meta_FDR | consistency | FDR_RE | n_holo_PDB | Known biological/pharmacological link |
|---|---|---|---|---|---|---|
| GALNS | 6.08 | 5.53e-8 | 0.83 | 0.0001 | 2 | Lysosomal sulfatase (no analgesic link) |
| VASH2 | 5.94 | 1.13e-7 | 0.83 | 0.275 | 6 | Vasohibin (no analgesic link) |
| ITPKC | 6.76 | 1.56e-9 | 0.83 | 0.551 | 1 | Inositol kinase (no analgesic link) |

  - (3b) Reverse-control and enrichment verdicts for the five ChEMBL-annotated targets:

| Target | Reverse-control AUC | Control passed? | Size-indep. ΔAUC p | Raw BH q | Size-indep. BH q | Full-library AUC | Verdict |
|---|---|---|---|---|---|---|---|
| ACVR1 | 0.797 | Yes | 0.584 | 0.0013 | 0.584 | 0.797 | FAIL (matches MW-only baseline) |
| ADRA2A | 0.532 | No | 0.0005 | 0.118 | 0.0025 | 0.532 | NS (only size-indep. passes BH; full-library AUC NS → inconclusive) |
| AXL | 0.880 | Yes | 0.141 | 5.5e-6 | 0.353 | 0.880 | FAIL (method validation only; size-indep. authoritative, CI contains 0) |
| MAPK14 | 0.779 | Yes | 0.5785 | 1.5e-4 | 0.584 | 0.779 | FAIL (matches MW-only baseline) |
| TNIK | 0.824 | Yes | 0.4435 | 3.3e-4 | 0.584 | 0.824 | FAIL (method validation only; size-indep. CI contains 0) |

  - Breadth flip: ADRA2A Tier-1 (620-drug) AUC 0.618 → full-library (3,085-drug) 0.532 (p = 0.118, NS). Sources: `results/tables/P6_reverse_control.csv`, `P6_enrichment_mw_confounder_check.csv`, `P6_BH_correction.csv`, `P6_breadth_chembl_power.csv`.
