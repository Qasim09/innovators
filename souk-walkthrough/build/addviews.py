"""Puts what views.js printed into config.js: python3 addviews.py a.json b.json"""
import json, re, sys, os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'config.js'); s = open(p).read(); v = json.loads(re.search(r'  views: (.*),\n', s).group(1))
for f in sys.argv[1:]: v.update(json.load(open(f)))
open(p, 'w').write(re.sub(r'  views: .*\n', lambda m: '  views: '+json.dumps(v, separators=(',', ':'))+',\n', s)); print({k: len(x) for k, x in v.items()})
