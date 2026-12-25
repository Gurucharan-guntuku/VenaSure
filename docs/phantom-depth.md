# Experimental depth calibration

This is a contrast-based reference matcher for a calibrated phantom, not an absolute depth sensor for human tissue.

1. Create a six-tube phantom with identical tubes and independently measured cover thicknesses. Use non-biological material and record the actual dimensions, not merely intended spacing.
2. Keep all LEDs on, the mount and camera height fixed, and ambient light unchanged. Use stable uniform illumination.
3. Open the depth page and centre a single dark tube vertically in the yellow box; clear gel should occupy the two teal reference boxes. Adjust reference spacing.
4. Lock camera settings. For each of six measured depths, enter the cover thickness in mm and record at least three fresh placements.
5. The browser compares centre intensity M with the mean background intensity B of both reference boxes: C = 100 × (1 − M/B). It checks for clipping, weak signal, uneven background and stable contrast. Six depth groups must have at least three readings and mean contrast must decrease strictly with depth.
6. Move the phantom and test a fresh placement. A result is shown only for a unique match within a recorded contrast range; overlap or out-of-range gives uncertainty.
7. Record actual depth, reported depth, no-match results and repeatability. Use distinct test placements and do not treat calibration data as validation.

## Limitations

Depth is confounded by illumination geometry, scattering, absorption, tube width, material, orientation, focus, camera settings, reflectance and noise. Matching a phantom reference does not establish clinical measurement accuracy. No accuracy, sensitivity or clinical outcome claims are made. This prototype does not use differential lighting or time-of-flight; all LEDs are simultaneously powered in the demonstrated setup.

## Suggested evaluation sheet

| Trial | Actual measured depth (mm) | Contrast (%) | Matched reference (mm) / uncertain | Absolute error (mm), if matched | Notes |
|---|---|---|---|---|---|
| | | | | | |

Report match rate and uncertainty separately from mean absolute error on matched trials. No measured results were provided for this repository.
