"""Makes the folder that goes on a website: python ship.py OUT. Every apartment and every passage becomes one file (shape, light, leaves and small pictures together)."""
import sys, os, re, glob, shutil, base64, json
import numpy as np
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); out = sys.argv[1]; os.makedirs(out+'/data', exist_ok=True); os.makedirs(out+'/img', exist_ok=True)
for f in ('index.html', 'style.css', 'viewer.js', 'stock.js', 'config.js', 'README.md'): shutil.copy(f'{here}/{f}', out)
shutil.copytree(here+'/vendor', out+'/vendor', dirs_exist_ok=True)
SIGN = np.array([c for c in range(33, 127) if c not in (34, 92, 60)], np.uint8)
def dense(m):        # base64 to two signs for every 13 bits (viewer.js: dense)
    a = np.frombuffer(base64.b64decode(m[1]), np.uint8); b = np.unpackbits(a, bitorder='little'); b = np.r_[b, np.zeros(-len(b) % 13, np.uint8)].reshape(-1, 13); v = b@(1 << np.arange(13)); out = np.stack([SIGN[v//91], SIGN[v % 91]], 1).ravel()
    return '"~'+str(len(v)*13//8-len(a))+out.tobytes().decode()+'"'
def copy(f, to): t = re.sub(r'"([A-Za-z0-9+/=]{1000,})"', dense, open(f).read()); open(to, 'w').write(t)
real = re.compile(r'(a[0-9a-z]+_\d+|w[0-9a-z]+)$'); cfg = open(here+'/config.js').read(); keys = re.search(r"full: \[([^\]]*)\]", cfg)[1].replace("'", '').replace(' ', '').split(','); inside = {k: set(map(int, re.findall(r'\d+', v))) for k, v in re.findall(r"'(\w+)': \[([^\]]*)\]", re.search(r'inside: \{(.*?)\}', cfg, re.S)[1])}
done = []
for f in sorted(glob.glob(here+'/data/*.js')):
    n = os.path.basename(f)[:-3]; home = re.sub(r'_(lm|leaf)$', '', n)
    if not real.match(home): copy(f, out+'/data/'+n+'.js'); continue
    if n != home: continue
    m = re.match(r'a([0-9a-z]+)_(\d+)$', n)
    if (int(m[2]) not in inside.get(m[1], ())) if m else n[1:] not in keys: continue          # not switched on yet
    pics = {os.path.basename(p)[len('r_'+n+'_'):-4]: 'data:image/jpeg;base64,'+base64.b64encode(open(p, 'rb').read()).decode() for p in sorted(glob.glob(f'{here}/img/r_{n}_*.jpg'))}
    txt = '\n'.join(open(f'{here}/data/{n}{s}.js').read().strip().rstrip(';')+';' for s in ('', '_lm', '_leaf'))+f'\n(self.SOUK_PICS=self.SOUK_PICS||{{}})[{json.dumps(n)}]={json.dumps(pics)};\n'
    open(f'{out}/data/{n}.js', 'w').write(re.sub(r'"([A-Za-z0-9+/=]{1000,})"', dense, txt)); done.append(n)
for p in glob.glob(here+'/img/*'):
    if not re.match(r'r_(a\d|w)', os.path.basename(p)): shutil.copy(p, out+'/img')
open(out+'/config.js', 'a').write('\nwindow.SOUK_CONFIG.packed = true;      // each apartment and passage is one file in data/\n')
print(len(done), 'homes and passages,', sum(len(f) for _, _, f in os.walk(out)), 'files,', sum(os.path.getsize(os.path.join(d, x)) for d, _, f in os.walk(out) for x in f)//2**20, 'MB')
