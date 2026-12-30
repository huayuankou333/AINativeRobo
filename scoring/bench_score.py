"""NL2Hardware development scorecard v1. Fail closed on inconsistent ledgers.
Task-specific verifiers supply evidence; this module never evaluates a product by name.
"""

from collections import Counter
from decimal import Decimal as Dec

WEIGHTS = dict(R=10, C=15, P=15, W=10, I=20, F=30)
NAMES = dict(R="工程重建", C="结构与工业设计", P="电路与 PCB", W="板外线束", I="产品交互", F="整机功能")
STATUS = dict(PASS="得分", FAIL="未达标", MISSING="缺交", PENDING="待补测", BLOCKED="未运行")
CASE_STATUS = dict(
    PASS="通过", FAIL="失败", INVALID="未激发", CONTROL="负对照", BLOCKED="未运行", ERROR="环境异常"
)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def rate(passed, total):
    require(0 <= passed <= total, "invalid pass count")
    return dict(passed=passed, total=total, pct=round(100 * passed / total, 2) if total else None)


def unique(items, label):
    require(items and len({i["id"] for i in items}) == len(items), label + ": empty or duplicate IDs")
    for i in items:
        require(i["id"] and i["evidence"] and i["detail"], label + ": evidence and explanation required")


def aggregate(items, cases, gates, planned, controls=()):
    """No normalization, no rounding before summation. A partial can be split into atoms."""
    unique(items, "items")
    unique(cases, "cases")
    unique(gates, "gates")
    require(
        len(planned) == len(cases) and set(planned) == {c["id"] for c in cases}, "incomplete trial ledger"
    )
    require({c["id"] for c in cases if c["status"] == "CONTROL"} == set(controls), "unexpected control set")
    require({i["id"][0] for i in items} == set(WEIGHTS), "six dimensions required")
    require(
        all(
            i["status"] in STATUS
            and Dec(str(i["weight"])).is_finite()
            and Dec(str(i["weight"])) > 0
            and i["rule"]
            for i in items
        ),
        "invalid score item",
    )
    require(all(c["status"] in CASE_STATUS for c in cases), "invalid case status")
    require(
        all(g["status"] in ("PASS", "FAIL", "PENDING") for g in gates)
        and any(g["id"] == "ID-01" for g in gates),
        "missing ID-01 or invalid gate",
    )

    def summarize(rows, maximum):
        counts = {s: sum((Dec(str(i["weight"])) for i in rows if i["status"] == s), Dec(0)) for s in STATUS}
        require(sum(counts.values()) == maximum, "incorrect total for " + rows[0]["id"])
        score = counts["PASS"]
        lost = counts["FAIL"] + counts["MISSING"]
        rest = counts["PENDING"] + counts["BLOCKED"]
        gate = Dec(maximum) * Dec(".6") if maximum != 100 else Dec(80)
        return dict(
            score=float(score),
            max=maximum,
            threshold=float(gate),
            lost=float(lost),
            open=float(rest),
            decided=float(maximum - rest),
            measured=float(score + counts["FAIL"]),
            ceiling=float(score + rest),
            status="PASS" if score >= gate else "FAIL" if score + rest < gate else "PENDING",
            by_status={k: float(v) for k, v in counts.items()},
        )

    dims = {
        d: {"name": NAMES[d], **summarize([i for i in items if i["id"][0] == d], w)}
        for d, w in WEIGHTS.items()
    }
    total = summarize(items, 100)
    counts = Counter(c["status"] for c in cases)
    trial = rate(counts["PASS"], counts["PASS"] + counts["FAIL"])
    verdicts = [g["status"] for g in gates] + [v["status"] for v in dims.values()] + [total["status"]]
    incomplete = (
        not trial["total"] or total["open"] or counts["INVALID"] or counts["ERROR"] or counts["BLOCKED"]
    )
    verdict = "FAIL" if "FAIL" in verdicts else "PENDING" if incomplete or "PENDING" in verdicts else "PASS"
    return dict(
        total=total,
        dimensions=dims,
        valid_cases=trial,
        case_counts=dict(counts),
        planned_product_cases=len(cases) - counts["CONTROL"],
        verdict=verdict,
        dimension_thresholds=rate(sum(v["status"] == "PASS" for v in dims.values()), 6),
        gates=gates,
        items=items,
        cases=cases,
    )
