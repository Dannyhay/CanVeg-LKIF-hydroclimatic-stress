"""Write the Octave job lines for every archived production and persistence run (one per line) to stdout.

Reconstructed during the audit from the archived output names and the parameters stored in each .mat
(out.cfg); the original job files were generated on the fly and not archived. Use with:
    python experiments/make_jobs.py [production|persistence|all] > jobs.txt
    python experiments/run_jobs.py jobs.txt 2
"""
import sys
what = sys.argv[1] if len(sys.argv) > 1 else 'all'
jobs = []
V = ['base', 'smclim', 'vpdclim']
if what in ('production', 'all'):
    # MY-LHP: needs the Lambir-stage Canveg.m (see model/README.md); calibrated Vcmax25 = 45, Ball-Berry slope = 8
    for y in range(2013, 2020):
        for a in 'NRS':
            for v in V:
                jobs.append(f"cv_cfg.year={y}; cv_cfg.variant='{v}'; cv_cfg.arm='{a}'; cv_cfg.tag='{a}'; cv_cfg.vcopt=45; cv_cfg.kball=8; run_lambir")
    # US-MMS: Vcmax25 = 60, slope = 8; arm G is the strong-stress arm; outputs out_mms/M<arm>_<variant>_<year>.mat
    for y in range(2000, 2024):
        for a in 'NRG':
            for v in V:
                jobs.append(f"cv_cfg.year={y}; cv_cfg.variant='{v}'; cv_cfg.arm='{a}'; cv_cfg.tag='M{a}'; cv_cfg.vcopt=60; cv_cfg.kball=8; run_mms")
    # GF-Guy, FR-Pue, FI-Hyy: run_gen reads calibration.json and anchors.json
    for site, yrs in [('GF-Guy', range(2017, 2023)), ('FR-Pue', range(2015, 2026)), ('FI-Hyy', range(2001, 2019))]:
        for y in yrs:
            for a in 'NRS':
                for v in V:
                    jobs.append(f"cv_cfg.site_code='{site}'; cv_cfg.year={y}; cv_cfg.variant='{v}'; cv_cfg.arm='{a}'; cv_cfg.tag='{a}'; run_gen")
if what in ('persistence', 'all'):
    tags = ['vcap'] + [f'vpp{p}s{s}' for p in ['00', '30', '60', '85'] for s in (1, 2, 3)] + [f'vtp{p}s{s}' for p in ['00', '50', '85', '95'] for s in (1, 2)]
    for t in tags:
        for y in range(2000, 2024):
            jobs.append(f"cv_cfg.year={y}; cv_cfg.variant='{t}'; cv_cfg.arm='R'; cv_cfg.tag='MR'; cv_cfg.vcopt=60; cv_cfg.kball=8; run_mms")
print('\n'.join(jobs))
print(f'# {len(jobs)} jobs', file=sys.stderr)
