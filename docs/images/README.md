# Comparison examples

The overview PNGs are original PCB Diff outputs from the bank and SCV2
comparisons illustrated in the example PDF reports. The routing detail is a
Before / Difference / After crop from the 5 November versus 18 November SCV2
comparison. Images come directly from comparison renders.

- `bank-overview.png`: exact top/bottom copper comparison for the two-layer bank board.
- `scv2-overview.png`: exact top/inner 1/inner 2/bottom copper comparison for SCV2.
- `scv2-routing-detail.png`: SCV2 top-copper region 1, showing Before, differences
  surviving 0.02 mm tolerance, and After at matching coordinates and scale.

Both runs used 50 pixels/mm, threshold 128/255, 0.02 mm secondary edge tolerance
and no coordinate offset. Green is added artwork, red is removed artwork, and
gray is unchanged artwork in the exact views and can include excluded fringes
in the tolerance-filtered crop. Images retain the original layer
geometry; areas are raster estimates. Gerber inputs are not included.
