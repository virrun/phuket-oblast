import sys, json, re, base64
raw = open(sys.argv[1]).read()
try:
    data = json.loads(raw)
except Exception:
    data = None
def find(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str) and len(v) > 1000 and v.lstrip()[0] not in '{[': return v
            r = find(v)
            if r: return r
    if isinstance(o, list):
        for v in o:
            r = find(v)
            if r: return r
    if isinstance(o, str) and len(o) > 1000:
        try: return find(json.loads(o))
        except Exception: return o
b = find(data) if data is not None else max(re.findall(r'[A-Za-z0-9+/=]{1000,}', raw), key=len)
b = b.split(',')[-1]
open(sys.argv[2], 'wb').write(base64.b64decode(b))
print(raw[:300].replace(b[:50], '<b64>') if b[:50] in raw[:300] else raw[:200])
