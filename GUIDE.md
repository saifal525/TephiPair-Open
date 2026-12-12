# TephiPair | Your first sounding comparison

A sounding is a vertical sample of the atmosphere. Start with two questions. Did the air become more favorable for rising parcels? Is that change local to one station? This exercise uses fictional profiles with deliberately strong contrasts. It takes about three minutes.

## 1. Compare two launches

Choose **Explore Demo Soundings**, then **Synthetic Alpha**, **Previous**, **Skew-T** and **Surface**. Select **Load latest**. A is 2 January at 12:00Z and B is the same day at 00:00Z. Z means UTC. The status strip shows a 12-hour gap. The examples use conventional observation cycles. Real balloons may launch before the nominal cycle time. TephiPair uses the time supplied by your file and never rounds an off-cycle observation to the nearest cycle.

![Previous cycle with two synthetic Alpha soundings](workstation.png)

Read from the bottom upward as pressure decreases. Hover over the black temperature line to inspect the closest measured level. The red line marks dewpoint. A small separation usually means higher relative humidity at that level. Compare both panels at the same pressure. The blue line follows a lifted parcel of air.

Find CAPE in the first table row. A has about 7,976 J/kg and B about 8,138 J/kg. A minus B is negative. Despite the larger surface temperature, the later profile has slightly less calculated buoyant energy. Check the moisture trace too. Use **Swap** to reverse the subtraction.

## 2. Ask a different question

Choose **Same cycle**. A stays at 12:00Z on 2 January. B moves to 12:00Z on 1 January. Comparing the same UTC hour helps reduce the influence of the daily heating cycle at one station.

![Daily comparison at 12 UTC showing a positive CAPE difference](same-cycle.png)

Now A minus B is about +1,547 J/kg. The sign changed because the reference time changed. Record both timestamps whenever you report a difference. If yesterday's cycle is missing, choose **Manual** and select the dates and times explicitly.

## 3. Compare two air masses

Select **Synthetic Bravo** as the first station, then **Cross station** and **Synthetic Alpha** for B. Choose **Tephigram**. Check that the gap is zero. Bravo has a large temperature–dewpoint separation near the ground. Alpha has much more low-level moisture.

![Dry Bravo and moist Alpha at the same UTC time on tephigrams](contrast.png)

Bravo has an inversion near the ground. Temperature increases with height through that layer, which can inhibit vertical mixing. Its missing energy values are shown as dashes. The calculation requires resolved buoyancy boundaries. A dash cannot be interpreted as zero.

## 4. Try a parcel and save your work

Turn off the toolbar's pan and zoom modes. On the black temperature trace, press near the surface and release higher up. The origin snaps to a reported level. Check the new origin pressure in the panel title. Watch how the blue path and diagnostics change. Choose a parcel preset to reset.

Use **Export charts** for a figure or **Diagnostics CSV** for a table. Choose a new filename. Include the station names, times, selected parcel and observation depths in your notes. For your own data, use **Open Soundings Folder** and inspect **Scan report** before interpreting the plots.

## Field guide

**Skew-T log-P** shows temperature on slanted lines and pressure on a logarithmic scale. **Tephigram** uses temperature and a measure of entropy. Both display the same observations on different grids.

**hPa** means hectopascals of pressure. Height is in metres when supplied. A pressure surface is not at a fixed height.

**Wind barbs** point toward the direction the wind comes from. A short stroke represents 5 knots, a long stroke 10 and a pennant 50. A hodograph plots the two horizontal wind components. Enable it in Settings.

**Surface** starts at the lowest reported level. **Mixed** blends the lowest 100 hPa. **Most unstable** selects a parcel with the highest equivalent potential temperature in the lowest 300 hPa.

**LCL** is the lifting condensation level, where a lifted parcel reaches saturation. **LFC** is the level of free convection, where it can rise buoyantly. **EL** is the equilibrium level, where positive buoyancy ends.

**CAPE** estimates energy available for buoyant ascent. **CIN** measures the barrier to that ascent. Both use joules per kilogram. High CAPE alone does not predict a thunderstorm. A lifting mechanism, moisture and wind structure also matter.

**Lifted Index** compares the environment and a lifted parcel at 500 hPa. Negative values mean the parcel is warmer. **Showalter Index** uses a parcel starting at 850 hPa. **K Index** and **Total Totals** combine temperatures and moisture at standard pressure levels to summarize instability. Compare these indices in local context.

**Precipitable water** is the equivalent liquid depth of water vapor in the sampled column. It is not a rainfall forecast. **Freezing height** marks the first downward crossing of 0 °C. **Lapse rate** describes temperature decrease per kilometre. **Bulk shear** measures the vector wind change between profile endpoints. Check that the two profiles cover similar depths.

TephiPair · Saif AlDarmaki productions · Saif Obaid Saif AlDarmaki
