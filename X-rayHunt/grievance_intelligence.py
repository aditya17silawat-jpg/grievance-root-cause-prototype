import re
from typing import List, Dict, Any


# 1. Privacy & Guardrail: Redact basic PII before text processing
def redact_pii(text: str) -> str:
    # Redact 10-digit mobile numbers
    text = re.sub(r"\b[6-9]\d{9}\b", "[REDACTED_PHONE]", text)
    # Redact email addresses
    text = re.sub(r"\b[\w\.-]+@[\w\.-]+\.\w+\b", "[REDACTED_EMAIL]", text)
    # Redact common name introduction phrases
    text = re.sub(r"(my name is\s+)(\S+)", r"\1[REDACTED_NAME]", text, flags=re.IGNORECASE)
    text = re.sub(r"(मेरा नाम\s+)(\S+)", r"\1[REDACTED_NAME]", text)
    return text


# 2. Tokenization supporting both Devanagari Hindi and Latin English tokens
def tokenize(text: str) -> set:
    cleaned = redact_pii(text).lower()
    words = re.findall(r"[\u0900-\u097F]+|[a-z0-9]+", cleaned)
    stopwords = {
        "hai", "hain", "ka", "ki", "ke", "se", "me", "mein", "aur", "nahi", "rahi", "raha",
        "the", "is", "are", "of", "in", "to", "for", "and", "not", "since", "days", "din"
    }
    return {w for w in words if w not in stopwords and len(w) > 1}


# 3. Duplicate / near-duplicate similarity score using Jaccard similarity
def text_similarity(tokens_a: set, tokens_b: set) -> float:
    if not tokens_a or not tokens_b:
        return 0.0
    return len(tokens_a & tokens_b) / len(tokens_a | tokens_b)


# 4. Rule-based root-cause hypothesis and preventive action recommendation
def recommend_intervention(
    department: str,
    service: str,
    repeat_count: int,
    reopened_count: int,
    sample_texts: List[str]
) -> Dict[str, str]:
    combined_text = " ".join(sample_texts).lower()

    if any(k in combined_text for k in ["pipeline", "पाइपलाइन", "leak", "लीकेज", "पानी", "water", "valve", "वाल्व"]):
        return {
            "root_cause": "Potential distribution pipeline leakage, valve issue, or supply schedule mismatch",
            "preventive_action": "Inspect the affected pipeline segment and valves on site, and audit recently closed tickets for incomplete repairs."
        }

    if any(k in combined_text for k in ["transformer", "ट्रांसफार्मर", "voltage", "वोल्टेज", "बिजली", "power", "cut", "tripping"]):
        return {
            "root_cause": "Local load imbalance or feeder/transformer maintenance gap",
            "preventive_action": "Review feeder load and fault logs for the affected transformer and schedule permanent fix instead of temporary resets."
        }

    if any(k in combined_text for k in ["ration", "राशन", "portal", "पोर्टल", "pension", "पेंशन", "certificate", "प्रमाण"]):
        return {
            "root_cause": "Workflow bottleneck, data sync delay, or service-level processing gap",
            "preventive_action": "Identify the exact stage where applications stall and review recurring rejections or partial closures."
        }

    return {
        "root_cause": f"Recurring service-delivery pattern in {department} - {service}",
        "preventive_action": "Audit resolution quality of closed tickets and run a targeted preventive review for the affected area."
    }


# 5. Core analytics engine for clustering, repeat detection, and intervention suggestions
def analyze_grievances(records: List[Dict[str, Any]], similarity_threshold: float = 0.45) -> List[Dict[str, Any]]:
    clusters = []

    for rec in records:
        safe_text = redact_pii(rec["text"])
        tokens = tokenize(safe_text)
        placed = False

        for cluster in clusters:
            same_scope = (
                cluster["department"] == rec["department"]
                and cluster["location"] == rec["location"]
                and cluster["service"] == rec["service"]
            )
            sim = text_similarity(tokens, cluster["token_union"])

            if same_scope and sim >= similarity_threshold:
                cluster["tickets"].append({
                    "ticket_id": rec["ticket_id"],
                    "clean_text": safe_text,
                    "timestamp": rec["timestamp"],
                    "status": rec["status"],
                    "reopened": rec.get("reopened", False),
                    "repeat_flag": rec.get("repeat_flag", False)
                })
                cluster["token_union"] |= tokens
                placed = True
                break

        if not placed:
            clusters.append({
                "department": rec["department"],
                "service": rec["service"],
                "location": rec["location"],
                "token_union": set(tokens),
                "tickets": [{
                    "ticket_id": rec["ticket_id"],
                    "clean_text": safe_text,
                    "timestamp": rec["timestamp"],
                    "status": rec["status"],
                    "reopened": rec.get("reopened", False),
                    "repeat_flag": rec.get("repeat_flag", False)
                }]
            })

    insights = []
    for idx, cluster in enumerate(clusters, start=1):
        tickets = cluster["tickets"]
        total_tickets = len(tickets)
        reopened_count = sum(1 for t in tickets if t["reopened"])
        repeat_flagged = sum(1 for t in tickets if t["repeat_flag"])

        is_recurring = total_tickets >= 2 or reopened_count > 0 or repeat_flagged > 0
        if not is_recurring:
            continue

        resolution_risk = (
            "High (Signal of incomplete or temporary resolution)"
            if (reopened_count > 0 or total_tickets >= 3)
            else "Moderate"
        )

        rec_action = recommend_intervention(
            department=cluster["department"],
            service=cluster["service"],
            repeat_count=total_tickets,
            reopened_count=reopened_count,
            sample_texts=[t["clean_text"] for t in tickets]
        )

        insights.append({
            "cluster_id": f"CL-{idx:03d}",
            "department": cluster["department"],
            "service": cluster["service"],
            "location": cluster["location"],
            "ticket_count": total_tickets,
            "reopened_count": reopened_count,
            "resolution_risk": resolution_risk,
            "root_cause": rec_action["root_cause"],
            "preventive_action": rec_action["preventive_action"],
            "sample_tickets": [t["clean_text"] for t in tickets]
        })

    insights.sort(key=lambda x: (x["ticket_count"], x["reopened_count"]), reverse=True)
    return insights


# 6. Sample dataset using aggregated locations and redacted PII
if __name__ == "__main__":
    sample_grievances = [
        {
            "ticket_id": "T101",
            "text": "My name is Rahul, phone 9826012345. Water pipeline leakage and low pressure in Ward 12 for 5 days.",
            "department": "Urban / Water Supply",
            "service": "Drinking Water Pipeline",
            "location": "Bhopal - Ward 12",
            "timestamp": "2026-11-10T09:30:00",
            "status": "Closed",
            "reopened": False,
            "repeat_flag": False
        },
        {
            "ticket_id": "T108",
            "text": "Water pipeline leakage and low pressure again in Ward 12 after previous closure.",
            "department": "Urban / Water Supply",
            "service": "Drinking Water Pipeline",
            "location": "Bhopal - Ward 12",
            "timestamp": "2026-11-18T11:15:00",
            "status": "Reopened",
            "reopened": True,
            "repeat_flag": True
        },
        {
            "ticket_id": "T115",
            "text": "Water pipeline leakage and low pressure again in Ward 12 despite previous closure.",
            "department": "Urban / Water Supply",
            "service": "Drinking Water Pipeline",
            "location": "Bhopal - Ward 12",
            "timestamp": "2026-11-25T08:45:00",
            "status": "Open",
            "reopened": False,
            "repeat_flag": True
        },
        {
            "ticket_id": "T120",
            "text": "Block B transformer voltage fluctuation causing frequent power cuts in evening.",
            "department": "Energy / DISCOM",
            "service": "Transformer & Voltage",
            "location": "Raisen - Block B",
            "timestamp": "2026-11-20T18:10:00",
            "status": "Closed",
            "reopened": False,
            "repeat_flag": False
        },
        {
            "ticket_id": "T129",
            "text": "Evening voltage fluctuation and transformer tripping again in Block B.",
            "department": "Energy / DISCOM",
            "service": "Transformer & Voltage",
            "location": "Raisen - Block B",
            "timestamp": "2026-11-27T19:00:00",
            "status": "Open",
            "reopened": True,
            "repeat_flag": True
        }
    ]

    results = analyze_grievances(sample_grievances)

    print("=== GRIEVANCE ROOT-CAUSE & REPEAT PREVENTION REPORT ===")
    print("Guardrail Note: Advisory only. No automated adverse action against citizens or officers.\n")

    for item in results:
        print(f"[{item['cluster_id']}] {item['department']} | {item['service']} | {item['location']}")
        print(f"  - Tickets in Cluster : {item['ticket_count']} (Reopened: {item['reopened_count']})")
        print(f"  - Resolution Quality : {item['resolution_risk']}")
        print(f"  - Likely Root Cause  : {item['root_cause']}")
        print(f"  - Preventive Action  : {item['preventive_action']}")
        print(f"  - Redacted Samples   : {item['sample_tickets']}\n")