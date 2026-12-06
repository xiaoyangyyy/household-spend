import os
keys = [k for k in os.environ if any(s in k.upper() for s in ("SSL", "PROXY", "CERT", "REQUESTS"))]
for k in sorted(keys):
    print(k, os.environ.get(k, "")[:160])
print("count", len(keys))
