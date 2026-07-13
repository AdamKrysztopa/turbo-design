NASA HECC Reference and Validation
==================================

This page documents the public NASA sources used to validate the HECC example in
`my_scripts/nasa-hecc.py` and provides a practical checklist for matching published trends.

Official NASA Sources
---------------------

1. NASA/CR-2014-218114/REV1 (Medic et al.)

   - Definitive HECC design report (geometry, design targets, CFD context)
   - PDF: https://ntrs.nasa.gov/api/citations/20180001471/downloads/20180001471.pdf
   - Citation: https://ntrs.nasa.gov/citations/20180001471

2. NASA/TM-20240003692/REV1 (Harrison)

   - User’s Guide for the HECC data archive (Design-Intent vs As-Manufactured, file formats)
   - PDF: https://ntrs.nasa.gov/api/citations/20250000831/downloads/TM-20240003692REV1_Harrison.pdf
   - Citation: https://ntrs.nasa.gov/citations/20250000831
   - Data archive ZIP: https://storage.googleapis.com/hecc-data/NASA-HECC-Data-Archive.zip

3. NASA/TM-2015-218455 (Braunscheidel et al.)

   - Stage and subcomponent performance measurements for validation
   - PDF: https://ntrs.nasa.gov/api/citations/20150019738/downloads/20150019738.pdf

Reference Targets Used in Script
--------------------------------

The HECC script currently tracks these reference design values:

- Mass flow: 4.95 kg/s (10.85 lbm/s inlet corrected)
- Total pressure ratio (tt): 4.68
- Polytropic efficiency: 85.5%
- Isentropic efficiency: 82.2%
- Work factor: 0.81

.. warning::

   This driver is being rebuilt on ``turbodesign.centrifugal``. The current
   ``turbodesign`` compressor path assumes an **axial** machine (``U1 == U2``,
   ``phi == 0``) and cannot model a centrifugal correctly -- it discards a factor
   of ~2.87 in relative total pressure and has no slip-factor model.

   See ``docs/centrifugal/00-root-cause-analysis.md`` and the plan of record,
   ``docs/centrifugal/02-tdd-plan.md``.

The script writes:

- ``NASA_HECC_validation_results.json`` (full spool/property export)
- ``NASA_HECC_validation_summary.json`` (reference vs calculated comparison and speed-line sweep)

Validation Checklist
--------------------

1. Run the case:

   .. code-block:: bash

      uv run my_scripts/nasa-hecc.py

2. Confirm tolerance checks in console and in ``NASA_HECC_validation_summary.json``:

   - PR target band: ±0.1 to ±0.2 around 4.68
   - Efficiency target band: within 2% to 3% of experiment

3. Tighten match as needed:

   - Adjust row-specific ``FixedPressureLoss`` values in the script.
   - Optionally replace fixed losses with advanced compressor loss models from the library.

4. Compare speed-line behavior:

   - The script evaluates 70%, 85%, 100%, and 105% speed points.
   - Compare trends against published HECC speed lines from NASA sources.

Geometry Dataset Guidance
-------------------------

- Use **Design-Intent** coordinates from the archive for pre-test design/CFD style matching.
- Use **As-Manufactured (Hot)** for closest match to tested hardware.
- The current script uses simplified/averaged geometry for a drop-in validation harness.

If exact coordinate matching is required, replace the approximated meridional curves in
`my_scripts/nasa-hecc.py` with tabulated archive coordinates.
