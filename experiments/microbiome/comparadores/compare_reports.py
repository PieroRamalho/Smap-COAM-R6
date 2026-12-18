"""Cross-check the independent H1-H5 reconstruction against the authors' summary tables."""
import json
from pathlib import Path
import os
for key in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[key]="1"
import numpy as np
import pandas as pd

D=Path(__file__).resolve().parent
T=D.parent/"tables"
study=json.loads((T/"hypotheses.json").read_text())
verify=json.loads((D/"audit_hyp.json").read_text())
assert set(study)==set("H1a H1b H1c H1c_gain H2 H3 H4 H5".split())
for key,v in study.items():
    assert v==verify["H1c_count" if key=="H1c_gain" else key],key
mine=pd.read_csv(D/"audit_hyp.csv")
mine["sub"]=mine.tag.map({"H2_high":"many","H2_low":"few","H4_C":"C"}).fillna("all")
summary=pd.read_csv(T/"contrasts.csv")
joint=mine.merge(summary,left_on=["h","k","a","b","sub"],right_on=["h","k","first","second","sub"],
                 how="left",validate="one_to_one")
assert len(joint)==30 and joint["first"].notna().all()
for one,two in [("n_x","nseries"),("origins","n_y"),("dm_better","good"),("negative","win")]:
    np.testing.assert_array_equal(joint[one],joint[two])
med=np.abs(joint["median"]-joint["pct"]).max()
p=np.abs(joint["wilcoxon"]-joint["p"]).max()
assert med<1e-9 and p<1e-9,(med,p)
cov=pd.read_csv(T/"coverage.csv").set_index("h")
for h in [1,3]:
    assert abs(cov.loc[h,"med"]/100-verify[f"H5_median_{h}"])<1e-12
output=dict(rows=len(joint),median_max_abs=med,p_max_abs=p,thresholds=study)
print(output)
(D/"agreement.json").write_text(json.dumps(output,indent=2)+"\n")

