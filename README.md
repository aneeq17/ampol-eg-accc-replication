# Ampol and EG: rebuilding the ACCC's local market test from public data

In June 2026 the ACCC cleared Ampol's A$1.1b acquisition of EG Australia, on the condition that 41 sites were sold to Metro Petroleum. It found competition concerns in 39 local markets, 19 of them in NSW. I rebuilt that analysis from free NSW FuelCheck data, ran it across the whole state, and checked prices after the deal completed on 30 June 2026.

- **Read the report:** [Ampol_EG_Local_Markets.pdf](Ampol_EG_Local_Markets.pdf)
- **Workbook (live screen, editable thresholds):** [Ampol_EG_Local_Markets.xlsx](Ampol_EG_Local_Markets.xlsx)

## Findings

1. **The regulator's numbers can be rebuilt from public data.** I matched the ACCC's pre- and post-merger site shares exactly in 13 of 19 NSW markets, and all four metrics (both shares, HHI and the change in HHI) in 11. Excluding Moama, which needs Victorian data, the average error on the post-merger share is 2 points.
2. **The ACCC's thresholds flag 37 NSW EG sites.** The 20 it acted on include 16 of these, an 80% recall. The other 21 flags, mostly small regional towns, were cleared after qualitative review.
3. **Early price signal.** Retained EG sites in concentrated markets used to price about 2 cpl below other EG sites. Since completion that discount has mostly closed (+1.7 cpl). The EG sites due to be sold show no change. The result is suggestive only: 18 stations, permutation p of about 0.05.

![Replication](charts/replication.png)
![Price gap](charts/price_gap.png)

## Method

- **Stations:** 2,408 FuelCheck stations with coordinates and brand. The pre-merger EG network (172 sites) was rebuilt from January to June 2026 price history.
- **Local markets:** 3km in urban areas and 10km in regional areas, with a 5km fallback, matching the ACCC's Statement of Reasons. Shares and HHI are computed on site counts.
- **Screen:** post-merger share of 40% or more, HHI over 2,000, and an HHI increase over 200.
- **Prices:** 301,174 U91 price changes from November 2025 to November 2026, converted to a daily end-of-day price. Each station is measured against the leave-one-out average of its region that day. The before/after comparison is run within the EG network, with a permutation test.

*Aneeq Mohamed, UNSW Economics (Econometrics and Finance), December 2026. Independent student research using public data, not legal or financial advice.*
