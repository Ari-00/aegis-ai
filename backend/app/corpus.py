"""Fictional data only. No evaluation labels in the index."""

import random

topics = [
    "Data retention",
    "Incident reporting",
    "Subcontractor terms",
    "Audit rights",
    "Data residency",
    "Access control",
    "Backup recovery",
    "Confidentiality",
    "Service restoration",
    "Data deletion",
]
vendors = "Northstar Meridian Cobalt Finch Arcwell Sequoia Lumen Juniper Vela Harbor Atlas Pinecrest Alto Clearview Bluejay Redwood Onyx Summit Delta".split()


def clauses(d, h, sub, audit, region, mfa, backup, secret, service, delete):
    return [
        f"Customer records may be retained for up to {d} days after termination.",
        f"Report security incidents within {h} hours of discovery.",
        f"Subcontractors {sub} obtain prior written approval.",
        f"The customer {audit} audit our operations annually.",
        f"Data residency is limited to {region}.",
        f"Multi-factor authentication is {mfa} for administrator access.",
        f"Complete a backup every {backup} hours.",
        f"Confidentiality obligations survive for {secret} years after termination.",
        f"Restore service within {service} hours of outage.",
        f"Delete user profiles within {delete} days of request.",
    ]


def sample(n=20):
    rng = random.Random(147)
    yield "Internal Security Standard", "Policy", clauses(
        30, 24, "must", "may", "India", "required", 24, 5, 4, 10
    )
    for i in range(n - 1):
        v = vendors[i % 19] + (f" {i//19+1}" if i >= 19 else "")
        kind = ["Contract", "DPA", "SLA", "Agreement"][i % 4]
        rows = clauses(
            rng.choice([30, 60, 90, 180]),
            rng.choice([12, 24, 72]),
            rng.choice(["must", "must", "need not"]),
            rng.choice(["may", "may not"]),
            rng.choice(["India", "India", "Germany"]),
            rng.choice(["optional", "required", "required"]),
            rng.choice([12, 24, 48]),
            rng.choice([3, 5, 7]),
            rng.choice([2, 4, 8]),
            rng.choice([10, 10, 30]),
        )
        if i % 5 == 0:
            rows[2] = ""
        if i % 7 == 0:
            rows[1] = "Report security incidents promptly after discovery."
        if i % 3 == 0:
            rows[0] = rows[0].replace(
                "may be retained for up to", "must be erased within"
            )
        if i % 4 == 1:
            rows[8] += " Except during scheduled maintenance."
        yield v + " " + [
            "Master Agreement",
            "Data Processing Addendum",
            "Service Schedule",
            "Vendor Agreement",
        ][i % 4], kind, [v + " • " + s for s in rows if s]
