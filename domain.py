title = "Enterprise risk & governance"
accent = "#12665f"
base = {"Name": "text", "Owner": "text"}
actions = {
    "Remediation": "memo",
    "Due": "date",
    "Status": ["Open", "In progress", "Closed"],
}
forms = {
    "Risks": {
        **base,
        "Likelihood": (1, 5),
        "Impact": (1, 5),
        "Residual likelihood": (1, 5),
        **actions,
    },
    "Controls": {
        **base,
        "NIST CSF 2.0": "text",
        "ISO 27001:2022": "text",
        "Assessment": ["Effective", "Partial", "Missing"],
        "Evidence": "memo",
        **actions,
    },
    "Privacy & AI": {
        **base,
        "Type": ["Personal data", "AI model"],
        "Purpose": "text",
        "Retention days": (1, 3650),
        "Human oversight": ["Yes", "No"],
        "Decision": ["Pending", "Approved", "Restricted"],
        **actions,
    },
}
seed = [
    ("Risks", n, o, str(l), str(i), str(r), a, "2027-03-15", s)
    for n, o, l, i, r, a, s in [
        (
            "Supplier data exposure",
            "Procurement",
            4,
            5,
            4,
            "Review sharing agreements",
            "Open",
        ),
        (
            "Privileged access drift",
            "IT operations",
            5,
            4,
            3,
            "Recertify admin grants",
            "In progress",
        ),
        (
            "Payment service disruption",
            "Resilience",
            3,
            5,
            2,
            "Exercise recovery plan",
            "In progress",
        ),
        ("Model output bias", "Analytics", 3, 4, 3, "Validate cohort metrics", "Open"),
        ("Retention exceptions", "Privacy", 4, 3, 2, "Expire old exports", "Open"),
        ("Lost endpoint", "IT operations", 2, 3, 1, "Verify disk protection", "Closed"),
        ("Inventory drift", "Facilities", 2, 2, 2, "Reconcile stock", "Open"),
        ("Missing restore logs", "Resilience", 1, 5, 1, "Review archive", "Closed"),
    ]
]
seed.extend(
    [
        ("Controls", n, o, a, b, c, e, m, "2027-02-10", s)
        for n, o, a, b, c, e, m, s in [
            (
                "Access reviews",
                "IT operations",
                "PR.AA-05",
                "A.5.18",
                "Partial",
                "Q4 admin roster",
                "Resolve outstanding owners",
                "Open",
            ),
            (
                "Backup verification",
                "Resilience",
                "PR.DS-11",
                "A.8.13",
                "Effective",
                "Restore drill log",
                "Archive report",
                "Closed",
            ),
            (
                "Asset inventory",
                "Facilities",
                "ID.AM-01",
                "A.5.9",
                "Missing",
                "No current register",
                "Import stocktake",
                "Open",
            ),
        ]
    ]
)
seed += [
    (
        "Privacy & AI",
        "Applicant screening",
        "Talent",
        "AI model",
        "Shortlisting",
        "90",
        "No",
        "Restricted",
        "Require reviewer",
        "2027-01-20",
        "Open",
    ),
    (
        "Privacy & AI",
        "Customer support logs",
        "Service desk",
        "Personal data",
        "Case analysis",
        "180",
        "Yes",
        "Approved",
        "Check deletion report",
        "2027-04-05",
        "In progress",
    ),
]


def analyze(rows):
    for x in rows:
        a = x["data"]
        if x["kind"] == "Risk appetite":
            continue
        if x["kind"] == "Risks":
            l, i, r = map(int, [a["Likelihood"], a["Impact"], a["Residual likelihood"]])
            if r > l:
                raise ValueError("Residual likelihood exceeds initial likelihood")
            score = r * i
            label = "High" if score >= 15 else "Moderate" if score >= 8 else "Low"
            note = f"Inherent {l * i} → residual {score}"
        elif x["kind"] == "Controls":
            label = a["Assessment"]
            score = {"Missing": 25, "Partial": 12, "Effective": 0}[label]
            note = a["NIST CSF 2.0"] + " / " + a["ISO 27001:2022"]
        else:
            label = a["Decision"]
            if (
                a["Human oversight"] == "No"
                and label == "Approved"
                and a["Type"] == "AI model"
            ):
                raise ValueError("Require oversight before AI approval")
            score = 0 if label == "Approved" else 20
            note = a["Type"]
        x.update(
            score=score, label=label, note=note + " · " + a["Status"] + " · " + a["Due"]
        )
    return enhance(rows)


def dashboard(title, caption, scope, group, flag, chart, series, guidance):
    buckets = {}
    for x in scope:
        k = group(x)
        item = buckets.setdefault(k, dict(name=k, ids=[], total=0))
        item["total"] += 1
        if flag(x):
            item["ids"].append(x["id"])
    return dict(
        title=title,
        caption=caption,
        buckets=sorted(buckets.values(), key=lambda b: -len(b["ids"])),
        chart=chart,
        series=series,
        guidance=guidance,
    )


# Extend the original fixtures without changing record identifiers.
departments = [
    "Procurement",
    "IT operations",
    "Resilience",
    "Analytics",
    "Privacy",
    "Facilities",
    "Finance",
    "Talent",
    "Commerce",
    "Logistics",
]
themes = [
    ("Unapproved access", "Review entitlements and remove dormant grants"),
    ("Unrecoverable archives", "Restore a representative sample and retain the log"),
    ("Untracked devices", "Reconcile managed endpoints with the register"),
    ("Missing audit events", "Test forwarding and review exceptions"),
    (
        "Unpatched business software",
        "Schedule supported releases and validate versions",
    ),
    ("Training gaps", "Reassign overdue awareness exercises"),
    ("Exposed stored records", "Check storage protection and review key access"),
    ("Unsafe data transfer", "Inventory transfer routes and retire exceptions"),
    ("Stale exposure inventory", "Reconcile advisories with asset owners"),
    ("Departed user access", "Reconcile exit dates with active accounts"),
]
refs = [
    ("PR.AA-05", "5.18"),
    ("PR.DS-11", "8.13"),
    ("ID.AM-01", "5.9"),
    ("PR.PS-04", "8.15"),
    ("PR.PS-02", "8.8"),
    ("PR.AT-01", "6.3"),
    ("PR.DS-01", "8.24"),
    ("PR.DS-02", "5.14"),
    ("ID.RA-01", "8.8"),
    ("PR.AA-01", "5.16"),
]
import random

rng = random.Random(2027)
for j in range(42):
    dep = departments[j % 10]
    threat, action = themes[(j // 10 + j % 10) % 10]
    l = rng.randint(2, 5)
    seed.append(
        (
            "Risks",
            dep + " / " + threat,
            dep,
            str(l),
            str(rng.randint(2, 5)),
            str(rng.randint(1, l)),
            action,
            f"2027-0{j % 6 + 1}-16",
            ["Open", "In progress", "Open", "Closed"][j % 4],
        )
    )
for dep in departments:
    for j, (nist, iso) in enumerate(refs):
        if (dep, nist) in [
            ("IT operations", "PR.AA-05"),
            ("Resilience", "PR.DS-11"),
            ("Facilities", "ID.AM-01"),
        ]:
            continue
        assessment = rng.choice(["Effective", "Effective", "Partial", "Missing"])
        seed.append(
            (
                "Controls",
                dep + " / " + themes[j][0],
                dep,
                nist,
                "A." + iso,
                assessment,
                "No current sample"
                if assessment == "Missing"
                else f"{dep} review packet {j + 1} / "
                + (
                    "signed off"
                    if assessment == "Effective"
                    else "exceptions outstanding"
                ),
                themes[j][1],
                f"2027-0{j % 6 + 1}-20",
                "Closed" if assessment == "Effective" else "Open",
            )
        )
forms["Risk appetite"] = {
    **base,
    "Maximum residual": (1, 25),
    "Decision rationale": "memo",
}
for j, dep in enumerate(departments):
    seed.append(
        (
            "Risk appetite",
            dep,
            "Risk committee",
            str([9, 8, 6, 10, 6, 12, 8, 8, 10, 12][j]),
            "Escalate exposure above this threshold to the departmental lead.",
        )
    )
# Fixed fictional baseline observations, independent of later register edits.
snapshots = [
    (
        "Q1",
        [
            min(25, int(row[5]) * int(row[4]) + rng.randint(-1, 5))
            for row in seed
            if row[0] == "Risks"
        ],
    ),
    (
        "Q2",
        [
            min(25, int(row[5]) * int(row[4]) + rng.randint(-1, 3))
            for row in seed
            if row[0] == "Risks"
        ],
    ),
]


def enhance(rows):
    limits = {}
    for x in rows:
        if x["kind"] == "Risk appetite":
            a = x["data"]
            if a["Name"] in limits:
                raise ValueError("Duplicate department threshold")
            limits[a["Name"]] = int(a["Maximum residual"])
            x.update(
                label="Threshold",
                score=limits[a["Name"]],
                note="Maximum accepted score",
            )
    risks = [x for x in rows if x["kind"] == "Risks"]
    for x in risks:
        a = x["data"]
        limit = limits.get(a["Owner"])
        if limit is None:
            x["note"] += " · Default appetite"
        limit = limit or 10
        x["breach"] = x["score"] > limit
        x["note"] += f" · Limit {limit} · " + (
            "Above appetite" if x["breach"] else "Within appetite"
        )
    return {
        "Above appetite": sum(x["breach"] for x in risks),
        "High residual risks": sum(x["score"] >= 15 for x in risks),
        "Control gaps": sum(x["label"] in ["Partial", "Missing"] for x in rows),
        "Outstanding actions": sum(
            x["data"].get("Status", "Closed") != "Closed" for x in rows
        ),
    }


def insight(rows):
    risks = [x for x in rows if x["kind"] == "Risks"]
    return dashboard(
        "Exposure above appetite",
        "Department · select a bar to review the breaches",
        risks,
        lambda x: x["data"]["Owner"],
        lambda x: x["breach"],
        "Mean residual score · synthetic quarters",
        [(k, round(sum(v) / len(v), 1)) for k, v in snapshots]
        + [("Current", round(sum(x["score"] for x in risks) / len(risks), 1))],
        "Prioritize high-impact risks above the approved department limit. Check control evidence before accepting closure.",
    )
