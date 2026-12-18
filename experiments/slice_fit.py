"""Level 2. Run this staged next to the method, without modifying reference files."""
from types import SimpleNamespace
import sys
from study import CFG, D, aggregate, micro


def main(name):
    if name == "energy":
        from energy import run
        run(1)
        aggregate(D / "energy_v2")
    elif name == "simulation":
        from simulation import sim
        job = CFG["level2"]
        sim((job["law"], job["panel"], job["library_size"]))
        aggregate(D / "simulation")
    elif name == "microbiome":
        from design import run
        import pandas as pd
        job = CFG["level2"]
        run([(job["series"], job["fold"], job["horizon"], 7)])
        record, = pd.read_csv(D / "folds.csv").to_dict("records")
        micro(SimpleNamespace(**record))
        aggregate(D / "micro")
    else:
        raise ValueError(name)


if __name__ == "__main__":
    main(sys.argv[1])
