"""Field-level routing for MAP.md and the result provenance tests.

Unless prefixed with replica/, data paths are relative to entrega/codigo in
the extracted workspace. Every item maps to the script writing the final value
and the input table(s) directly determining it.
"""
from pathlib import Path
from difflib import unified_diff
from hashlib import sha256
import re
P = "exports/publish.py"
D = "exports/diagnosticos.py"
L = "exports/limites.py"
R = "exports/precision.py"
Y = "exports/energia/tables.py"
B = "exports/ponte/escrever.py"
MICRO = "micro/test.csv"
BENCH = "comparadores/results/scores.csv"
BOOT = f"{MICRO}, tables/unpenalised.csv, {BENCH}"
FOLDS = "folds.csv"
CONTRASTS = "tables/contrasts.csv"
WINDOWS = "replica/energia/calendar.csv, replica/energia/runs/*/{choices,validation,test}.csv"
LIMITS = ("micro/{test,choices}.csv, replica/ponte/{eps,ma,presence,presence_ma,presence_eps,"
          "presence_eps_ma,h3_*,h7_*}_{pred,choices}.csv")
BOUNDED = "simulation/test.csv, simulation_bounded/test.csv, simulation.py"
PAIRS = ("replica/ponte/comparisons.csv, replica/ponte/{eps,ma}_pred.csv, "
         "replica/ponte/retry_choices.csv, micro/test.csv")
MACROS = {}


def record(keys, source, writer=P):
    for name in keys.split():
        if name in MACROS:
            raise ValueError(f"Duplicate macro mapping: {name}")
        MACROS[name] = writer, source


record("levelsA levelsB slopenominal slopeshifted slopeintegral", "tables/crossing.csv")
record("exDay exE exTau exTheta exM", "tables/example.csv")
record("panels", "simulation/test.csv")
for axis in ("LocalAR", "AgainstMA", "LocalMA", "GlobalMA"):
    record(f"change{axis} error{axis} wins{axis}", "simulation/test.csv")
record("distGar distLar distGma distLma diffQuad", "tables/oracle_distance.csv")
for h in ("One", "Three", "Seven"):
    for axis in ("State", "StateMA", "Mem", "GlobalMem"):
        key = axis + h
        record(f"{key} wins{key} gain{key}", CONTRASTS)
    record(f"orig{h} DM{h}", CONTRASTS)
    record(f"coverLocal{h} coverResidual{h} coverFree{h}", "tables/cover_free.csv")
    record(f"covered{h}", "tables/coverage.csv")
    for group in ("All", "Low", "High"):
        record(f"anchor{group}{h} n{group}{h}", "tables/removal.csv")
record("numberASV newGroup seriesRare diffRare pRare diffFew shortMedian shortP", CONTRASTS)
record("allFolds eligibleFolds validSeven maxFeasible maxShort totalLarge", FOLDS)
record("nFlip nTied", "tables/grid_diagnosis.csv")
record("betterShort", "tables/hypotheses.json")
record("shortFlags", "micro/choices.csv")
record("shortAgain shortCount shortFailures", "tables/short_check.csv")
record("nMonth timeLong timeLongControl controlMonth", "tables/energy.csv")
for which, suffix in (("Chosen", ""), ("Fixed", "_fixed")):
    record(" ".join("rec" + which + c for c in "ADF"),
           "energy_v2/monthly_1/recursive" + suffix + ".csv")
record("freeSmapOne freeSmapThree", "tables/free_comparisons.csv")
record("oldSmapOne oldSmapThree", CONTRASTS)
sim = "simulation/S_*_7/{test.csv,choices.csv,forecast.npz}"
for family in ("Time", "Joint"):
    record(" ".join("s" + family + field for field in
                    "Count Share Risk Low High Diff RiskDiff".split()), sim, D)
record("sPanel sDay sJmean sLmean sObs sTheta sThetaL sLval sJval sTval sGval "
       "sTrue sMassL sMassJ sMassTrue", sim, D)
record("betaPp smapPp seasonDiff seasonGain", "energy_v2/test.csv, ribeiro/forecasts.csv", D)
record("drawsUsed", BOOT, D)
# Separate bound.tex, the same file for the article and the supplement.
BOUND_KEYS = ["altStateGain"]
BOUND_KEYS += [f"zero{arm}{pair}{field}" for arm in ("Alt", "Ind", "Val")
               for pair in ("JT", "JrTr") for field in ("", "Range", "Wins")]
BOUND_KEYS += [f"zeroInd{pair}{h}{field}" for h in ("Three", "Seven")
               for pair in ("JT", "JrTr") for field in ("", "Range", "Wins")]
BOUND_KEYS += [f"zeroLoss{arm}{model}" for model in "JT" for arm in ("Main", "Alt", "Ind")]
record(" ".join(BOUND_KEYS), LIMITS, L)
SHARE_KEYS = ["shareLow", "shareHigh", "shareBoundLow", "shareBoundHigh", "boundState", "boundStateError"]
record(" ".join(SHARE_KEYS), BOUNDED, L)
HIDDEN_KEYS = ["hiddenBeatMean", "hiddenBeatLast", "hiddenExcess"]
record(" ".join(HIDDEN_KEYS), "replica/ponte/hidden.csv", L)
LAST_KEYS = ["lastOne", "lastThree", "lastSeven"]
record(" ".join(LAST_KEYS), "last_scores.csv", L)
ONES_KEYS = ["onesCount", "onesSeries", "observedTotal"]
record(" ".join(ONES_KEYS), "inputs.zip", L)
BOUND_KEYS += SHARE_KEYS + HIDDEN_KEYS + LAST_KEYS + ONES_KEYS

# Separate precision.tex, the same file for the article and the supplement.
HORIZONS = ("One", "Three", "Seven")
MEASURED = "none_scores.csv, none_choices.csv, micro/test.csv"
CODINGS = "micro/test.csv, comparadores/results/scores.csv, replica/ponte/{eps,clip,presence,ma,presence_ma}_pred.csv"
PRECISION = {
    "simulation/test.csv": [k + f for k in ("simStateS", "simStateTS", "simTimeT", "simErrorT") for f in ("", "Error")],
    "floor_scores.csv, simulation/test.csv": ["floorLow", "floorHigh", "floorErrorLaw", "floorWithG", "floorWithoutG", "floorWithS",
        "floorWithoutS"] + [k + f for k in ("floorErrorGain", "floorStateLoss", "floorTimeGain") for f in ("", "Error")],
    "micro/*_7/{test.csv,forecast.npz}, tables/unpenalised.csv":
        [k + m + h for k in ("mass", "gap") for m in ("Free", "Local", "Residual") for h in ("One", "Three")],
    "energy_v2/*/test.csv, ribeiro/{ar,monthly}.csv":
        ["seasonRange", "seasonClassic", "seasonClassicRange", "dailyStateWeekRange", "dailyStateMonthRange", "dailyStateTwoMonthsRange",
         "monthStateRange", "dailyMemoryWeek", "dailyMemoryMonth"],
    "energy_v2/monthly_1/recursive_fixed.csv": ["fixedErrors", "recursiveErrors"],
    MEASURED: [k + h + f for h in HORIZONS for k, fields in (("measuredOrigins", ("",)), ("measuredState", ("", "Range")),
               ("measuredError", ("", "Range")), ("imputedGain", ("", "Range"))) for f in fields]
              + ["measuredFolds", "measuredMedian", "measuredMax"],
    CODINGS: [k + f for k in ("zibCoding", "smapMain", "smapAlt", "smapInd", "smapTimeInd", "sameLimit") for f in ("", "Range")]
             + [f"errorLoss{arm}{m}" for m in "JT" for arm in ("Main", "Alt", "Ind")],
    "tables/example.csv, micro/test.csv": ["exLossG", "exLossJ", "exLossJr"],
    "tables/selection.csv, micro/test.csv": [k + s for k in ("keptPlain", "keptError") for s in ("", *HORIZONS)],
}
for source, keys in PRECISION.items():
    record(" ".join(keys), source, R)
PRECISION_KEYS = [k for keys in PRECISION.values() for k in keys]

GAPS = "tables/delta.json from micro/*_1_7/{test.csv,forecast.npz}"
GAP_KEYS = ("gapNode gapRest gapFirst gapSecond gapOrigins gapEligible gapSeries gapPositive "
            "gapChoice gapSmall gapLimited gapNear gapOther gapCut gapNearError gapOtherError "
            "gapFlipA gapFlipB gapClearA gapClearB gapFlatA gapFlatB gapOpposite gapTies").split()
record(" ".join(GAP_KEYS[:4]), "tables/delta.json, constructed uniform example", "exports/delta.py")
record(" ".join(GAP_KEYS[4:]), GAPS, "exports/delta.py")

# In the order of the tables in the article (3 to 10) and in the supplement (S1 to S17).
TABLES = {
    "artigo/laws.tex": (P, "tables/simulation.csv"),
    "artigo/chosen.tex": (P, "tables/selection.csv"),
    "artigo/micro_contrasts.tex": (D, BOOT + ", " + CONTRASTS),
    "artigo/benchmarks.tex": (D, BOOT + ", tables/free_comparisons.csv"),
    "artigo/gaps.tex": ("exports/delta.py", GAPS),
    "artigo/energy_scores.tex": (P, "tables/energy.csv"),
    "artigo/years.tex": (Y, WINDOWS),
    "artigo/seasonal.tex": (R, "ribeiro/{ar,monthly}.csv"),
    "suplemento/series.tex": (R, "series_info.csv"),
    "suplemento/support.tex": (P, "tables/selection.csv"),
    "suplemento/hidden.tex": (L, "replica/ponte/hidden.csv"),
    "suplemento/measured.tex": (R, MEASURED),
    "suplemento/laws_control.tex": (P, "tables/simulation.csv"),
    "suplemento/bounded.tex": (L, BOUNDED),
    "suplemento/laws_pairs.tex": (R, "simulation/test.csv, simulation_bounded/test.csv"),
    "suplemento/benchmark_h.tex": (P, CONTRASTS),
    "suplemento/anchor.tex": (P, "tables/removal.csv"),
    "suplemento/bridge.tex": (B, PAIRS),
    "suplemento/presence.tex": (L, LIMITS),
    "suplemento/presence_h.tex": (L, LIMITS),
    "suplemento/energy_settings.tex": (P, "energy_v2/choices.csv, energy_v2/*/screen.csv"),
    "suplemento/energy_ranges.tex": (R, "energy_v2/*/test.csv"),
    "suplemento/years_full.tex": (Y, WINDOWS),
    "suplemento/ribeiro.tex": (P, "ribeiro/reference.csv"),
    "suplemento/gap_steps.tex": ("exports/delta.py", GAPS),
}
OUTPUTS = sorted([*TABLES, "artigo/bound.tex", "suplemento/bound.tex",
                  "artigo/precision.tex", "suplemento/precision.tex",
                  "artigo/numbers.tex", "suplemento/numbers.tex",
                  "artigo/gap_values.tex", "suplemento/gap_values.tex"])


def load(folder, name):
    """Preserve spaces, spelling and precision. Only platform line endings vary."""
    return (Path(folder) / name).read_text(encoding="utf8")


def definitions(directory, name="artigo/numbers.tex"):
    result = {}
    for line in load(directory, name).splitlines():
        m = re.fullmatch(r"\\newcommand\{\\([A-Za-z]+)\}\{(.+)\}", line)
        if not m or m[1] in result or not re.search(r"\d", m[2]):
            raise ValueError(f"{name} invalid, duplicate, or incomplete macro {line!r}")
        result[m[1]] = m[2]
    return result


def cells(directory, name):
    """Yield (row, column, formatted value), including labels and compound cells."""
    row = 0
    for line in load(directory, name).splitlines():
        if "&" not in line or not line.rstrip().endswith(r"\\"):
            continue
        row += 1
        for j, token in enumerate(line.rstrip()[:-2].split("&"), 1):
            yield row, j, token.strip()


def trace(directory):
    """Return the actual emitted macro and table fields, including grouped values."""
    article = definitions(directory)
    bound = definitions(directory, "artigo/bound.tex")
    if article != definitions(directory, "suplemento/numbers.tex"):
        raise ValueError("The two generated numbers.tex files disagree")
    gap = definitions(directory, "artigo/gap_values.tex")
    if set(gap) != set(GAP_KEYS) or gap != definitions(directory, "suplemento/gap_values.tex"):
        raise ValueError("Inconsistent signed-gap diagnostics")
    if bound != definitions(directory, "suplemento/bound.tex"):
        raise ValueError("The two generated bound.tex files disagree")
    precision = definitions(directory, "artigo/precision.tex")
    if set(precision) != set(PRECISION_KEYS) or precision != definitions(directory, "suplemento/precision.tex"):
        raise ValueError("Inconsistent precision.tex files")
    if (set(bound) != set(BOUND_KEYS)
            or set(article) != set(MACROS) - set(bound) - set(gap) - set(precision)):
        raise ValueError("Macro names do not match the lineage registry")
    for key, value in {**article, **bound}.items():
        fn = "artigo/bound.tex" if key in bound else "artigo/numbers.tex"
        yield fn, key, value, *MACROS[key]
    for key, value in precision.items():
        yield "artigo/precision.tex", key, value, *MACROS[key]
    for key, value in gap.items():
        yield "artigo/gap_values.tex", key, value, *MACROS[key]
    for fn, route in TABLES.items():
        found = list(cells(directory, fn))
        if not found:
            raise ValueError(f"No generated cells found in {fn}")
        for row, column, value in found:
            if re.search(r"\d", value):
                yield fn, f"r{row}c{column}", value, *route


def check(candidate_dir, baseline_dir):
    """Read-only publication gate. Fail on *any* change to a result fragment."""
    errors = []
    for name in OUTPUTS:
        try:
            candidate = load(candidate_dir, name)
            baseline = load(baseline_dir, name)
        except FileNotFoundError as e:
            errors.append(f"Missing input: {e.filename}")
            continue
        if candidate != baseline:
            errors.extend(unified_diff(baseline.splitlines(True), candidate.splitlines(True),
                                       fromfile=f"reference/{name}", tofile=f"candidate/{name}",
                                       n=0, lineterm=""))
    if errors:
        raise ValueError("LaTeX regression failed. Preserve the reference and report the "
                         "discrepancy in KNOWN_DIFFERENCES.md.\n" + "\n".join(errors))
    fields = list(trace(candidate_dir))
    return {"files": len(OUTPUTS), "macros": len(MACROS), "tables": len(TABLES),
            "numeric_cells": len(fields) - len(MACROS),
            "sha256_lf": {n: sha256(load(candidate_dir, n).encode()).hexdigest() for n in OUTPUTS}}
