# Florida Agricultural Nutrient and Water Quality Digital Twin
Southwest Florida | Historical research prototype | Water years 2023 and 2024

[Explore the interactive twin](https://mikegeoai.com/florida/) · [Read the three research figures](Florida_Field_and_River.pdf)

![Field runoff preview](Florida_Preview.png)

Open Florida_Twin.html locally in a browser. No server or sign-in is needed. Select a water year, change the scenario and explore daily values. Export view downloads a CSV. Florida_Field_and_River.pdf includes three figures.

## Research question
How much can routine monitoring miss when nitrogen moves during short runoff events? A simulated field illustrates event concentration in time. A separate river record allows a retrospective experiment with sampling frequency. This project neither routes the hectare to the lock nor identifies a farm's contribution. It does not stream live sensor data.

## Records and units
Exact retrieval URLs are in sources.json. Frozen inputs in data/ allow offline replication.
- USGS https://waterdata.usgs.gov/monitoring-location/USGS-02292900/ at Franklin Lock (S-79). Approved daily means only. q is discharge in m³/s converted from ft³/s (00060). n is nitrate plus nitrite as nitrogen in mg N/L (99133), distinct from total N. ec is specific conductance in µS/cm (00095), series fa469f9b93f6496e871ea15393dde01a. No phosphorus is modeled.
- Iowa Environmental Mesonet https://mesonet.agron.iastate.edu/request/download.phtml hourly ASOS p01i precipitation at RSW, backed up by FMY. Late-hour reports nearest minute 53 represent the preceding hour. Assign to hour start in fixed EST, convert inches to mm and treat traces as zero. See hydro.py. Airport rain is a spatial proxy. Backup and unresolved hours (zero filled) respectively total 150 and 85 in WY2023, 75 and 1 in WY2024. Storm runoff could be underestimated, especially in WY2023.
- Water years run October through September and are named by the ending year. field.csv includes warm-up from January 2019. daily.csv starts October 2019. Empty measurements remain missing.

## Field experiment
EPA SWMM 5.2.4, one pervious hectare, 100 m width, 0.3% slope, Manning n 0.2, depression storage 4 mm, evaporation 4 mm/day. Green-Ampt suction 110 mm, initial deficit 0.25. At saturated hydraulic conductivities of 3, 10 and 30 mm/h, modeled WY2024 surface runoff was 378.2, 131.9 and 7.0 mm respectively under 1,484.4 mm of rain. The middle case generated 90.6 mm on June 12–13 alone. These are assumed soil settings, not site estimates.

Surface export (kg N/ha) = 0.01 × runoff (mm) × assumed NOx-N (mg N/L). SWMM runs include 1.0 for all soils and 0.7 for the middle soil. The interface scales linearly under constant concentration. The middle case changes from 1.32 to 0.92 kg N/ha by construction. No fertilizer effect, groundwater transport, plant uptake or lysimeter drainage is inferred. Five-minute and one-minute middle runs differ by about 0.5% in full-period runoff. Inspect swmm/*.rpt for balances. CSV integration uses reported intervals and may differ slightly from internal totals.

## River experiment
kg is a daily proxy equal to 86.4 × q × n. Daily averages lose within-day covariance. This is not an official load product. WY2023 and WY2024 contain 361 and 356 paired days with 414.61 and 501.60 metric tonnes respectively over those days only. For every possible starting offset from October 1, retain every 7th, 14th or 28th concentration, skip missing samples, interpolate linearly and hold the nearest endpoint outside the sample range. Compare on identical paired days using daily discharge. sampling.csv gives 98 schedules. Weekly absolute errors stayed below 3.4%, while 28-day errors reached about 15%. Daily means stand in for samples. Actual grab samples can differ. The ranges describe start dates, not statistical confidence limits.

## Same-day machine learning
quality.py uses 994 training days (WY2020–22) and 669 later test days (WY2023–24). Require complete predictors and target and no unresolved rain in the last seven days. Compare monthly training means with two random forests (300 trees, minimum leaf 5, feature fraction 0.8, seed 42). Inputs include seasonal sine/cosine, discharge and trailing 7/30-day means, conductance and its 7-day mean (at least five values), rainfall and its 7-day sum. The second forest adds simulated middle-case runoff today and over seven days. No nitrogen lags. Predictions require same-day observations and are for retrospective reconstruction.

Test MAE (mg N/L) was 0.0747 for seasonal, 0.0656 for no_swmm and 0.0663 for rf with runoff. Adding runoff did not help. Both forests underestimated aggregate paired test load by about 23%. The runoff model's R² was −0.007 in WY2023 and 0.549 in WY2024. Use metrics.csv for year-specific scores. Predictions should not replace monitoring.

## Field validation proposal for Immokalee
Pair on-site rain and soil moisture with separate measurements of surface flow and lysimeter drainage. Collect event samples during rising flow and recession alongside weekly sampling. Analyze nitrogen species and phosphorus separately. Calibrate runoff against measured flow first, then evaluate event mass on held-out storms and fields. Compare weekly and event-triggered designs at equal sample counts before recommending a schedule.

## Reproduce
Use Python 3.12 in a fresh environment in the extracted folder. Install dependencies once. Running the scripts replaces derived files.

    python -m pip install -r requirements.txt
    python hydro.py
    python refine.py
    python quality.py
    python figures.py
    python build.py
    python package.py

The dashboard uses precomputed scenarios. To update the record, review source coverage, station series and missing hours, then revise the fixed date ranges and figure annotations before rebuilding.
