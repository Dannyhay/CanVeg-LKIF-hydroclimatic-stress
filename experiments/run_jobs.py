import os
"""Run Octave CanVeg jobs (one per line of a job file) with a 2-process pool."""
import sys, subprocess, os, re
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.environ.get('CANVEG_RUN_DIR', '.')); os.makedirs('logs', exist_ok=True); os.makedirs('jobs', exist_ok=True)
lines = [l.strip() for l in open(sys.argv[1]) if l.strip()]
def run(cmd):
    tag = re.search(r"tag='([^']+)'", cmd).group(1); var = re.search(r"variant='([^']+)'", cmd).group(1)
    yr = re.search(r"year=(\d+)", cmd).group(1); name = f'{tag}_{var}_{yr}'
    outdir = 'out_mms' if 'run_mms' in cmd else 'out'
    if 'run_gen' in cmd:
        name = re.search(r"site_code='([^']+)'", cmd).group(1) + '_' + name; outdir = 'out_s5'
    if os.path.exists(f'{outdir}/{name}.mat'): return f'SKIP {name}'
    jf = f'jobs/{name}.m'; open(jf,'w').write(cmd + '\n')
    with open(f'logs/{name}.log','w') as lg:
        subprocess.run(['octave','--no-gui','--quiet', jf], stdout=lg, stderr=subprocess.STDOUT)
    txt = open(f'logs/{name}.log', errors='ignore').read()
    m = [l for l in txt.splitlines() if l.startswith('DONE') or l.startswith('error')]
    return f'{name}: ' + (m[-1] if m else 'no status')
with ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv)>2 else 2) as ex:
    for r in ex.map(run, lines): print(r, flush=True)
