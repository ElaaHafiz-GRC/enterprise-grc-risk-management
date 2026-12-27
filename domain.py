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
    return {
        "High residual risks": sum(x["label"] == "High" for x in rows),
        "Control gaps": sum(x["label"] in ["Partial", "Missing"] for x in rows),
        "Governance pending or restricted": sum(
            x["label"] in ["Restricted", "Pending"] for x in rows
        ),
        "Open actions": sum(x["data"]["Status"] != "Closed" for x in rows),
    }
