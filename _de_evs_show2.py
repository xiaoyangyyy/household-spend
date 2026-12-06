import importlib.util
spec = importlib.util.spec_from_file_location("show", r"D:\555\household-spend\_de_evs_show.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
from pathlib import Path
for name in (
    "de_evs_ngt_fbg.html",
    "de_evs_ngt_nlb.html",
    "de_evs_ngt_hhgr.html",
    "de_evs_ngt_hnek.html",
    "de_evs_ngt_hhtyp.html",
    "de_evs_energie.html",
):
    mod.show(Path(r"D:\555\household-spend\_probe") / name)
    print()
