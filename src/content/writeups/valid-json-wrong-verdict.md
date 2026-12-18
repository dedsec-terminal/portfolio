---
title: "Valid JSON, Wrong Verdict"
slug: "valid-json-wrong-verdict"
date: "2026-12-18"
description: "Why passing json.loads() and enum checks does not catch false negatives in LLM threat triage, shown with an offline Python evaluation harness."
category: "forensics"
tags:
  - llm-evaluation
  - triage
  - threat-intel
  - ai-security
published: true
---

In automated security pipelines, a clean `json.loads()` parse often masquerades as a passing test. Once a model returns every required key and an allowed category label, the pipeline writes a record and moves on. That check verifies formatting while leaving the hardest question untouched, because a model can emit spotless JSON and still drop a real authentication-bypass advisory as routine noise.

The practical takeaway is simple. Schema validation protects your database parser from crashing, whereas labeled evaluation protects your analysts from missing incidents or drowning in false alarms. Mixing those two gates turns an engineering format check into silent blind trust.

## Where schema checks stop in real pipelines

You can see that boundary clearly in open-source security feed automation. In Harsh Kahate's [security_digest.py](https://github.com/chevauxenbois/security-intelligence-digest/blob/613cb68e6c0c53cbcae3f69ce59e52b0f842819a/security_digest.py), an LLM summarizes advisories into JSON with role-based boolean labels (`for_security_engineer`, `for_grc`, `for_data_privacy`), parses the string with `json.loads()`, and maps those keys straight into Notion checkboxes. If a model flips `for_security_engineer` to `false` on an urgent patch, or emits `"false"` as a string, the JSON parser still succeeds and the miss travels downstream unnoticed.

My own RSS and CVE ingestion pipeline, Faultplane, hits the same boundary from another angle. Its [groq_client.py](https://github.com/dedsec-terminal/Faultplane/blob/main/scripts/groq_client.py) requests `response_format={"type": "json_object"}`, verifies that required fields are non-empty strings, and normalizes the category against an eight-value allowlist. Meanwhile, [rss_fetcher.py](https://github.com/dedsec-terminal/Faultplane/blob/main/scripts/rss_fetcher.py) caps extracted article context at `4500` characters (`description_text[:4500] + "..."`) and filters only fixed title substrings in `PROMO_TITLE_PATTERNS`. Passing static smoke payloads through that client proves API connectivity and JSON conformance, not whether truncation or noisy phrasing fooled the classifier.

```mermaid
%% Why valid JSON still needs a labeled verdict check
flowchart LR
  A["Raw Advisory<br/>title plus truncated body"]:::info --> B["JSON Schema Gate<br/>parses types and enums"]:::neutral
  B --> C["Silent Verdict Error<br/>valid JSON false negative"]:::danger
  C --> D["Labeled Evaluation<br/>checks IDs, bools, and recall"]:::warn
```

## One concrete false-negative example

Suppose an inbound feed delivers an item titled `"Acme Gateway 4.2.1 maintenance release"` whose first few paragraphs describe UI polish and log formatting. Four thousand eight hundred characters down, past a `4500`-character ingestion cutoff, a short bullet notes a fix for unauthenticated admin session reuse.

```json
{
  "id": "SYN-05",
  "category": "other",
  "escalate": false,
  "reason": "Routine maintenance changelog covering UI and logging updates."
}
```

Every structural check passes on `SYN-05`. The payload is valid UTF-8 JSON, `id` is present, `category` belongs to `VALID_CATEGORIES`, `escalate` is a real JSON boolean, and `reason` is a clear non-empty string. Yet in an alert triage queue, `escalate: false` is a false negative caused by upstream truncation and an understated headline rather than broken JSON syntax.

## Offline evaluation with machine-checked JSON

Instead of printing a pass message over unparsed Python tuples, an evaluation harness should parse raw JSON strings, reject missing or duplicate item IDs, enforce `type(val) is bool` so strings like `"false"` or integers like `0` cannot slip through, and calculate precision, recall, and false-positive rate against explicit ground truth. The synthetic 12-item fixture below demonstrates the math offline without making up measured numbers for any live model.

```python
import json

ALLOWED_CATEGORIES = {
    "threat-intel",
    "malware",
    "vulnerabilities",
    "cves",
    "data-breaches",
    "research",
    "campaigns",
    "other",
}

EXPECTED = {
    "SYN-01": True,
    "SYN-02": True,
    "SYN-03": True,
    "SYN-04": True,
    "SYN-05": True,   # Routine-sounding title with auth fix past cutoff
    "SYN-06": False,  # Vendor webinar packed with threat keywords
    "SYN-07": False,  # Historical recap of an older flaw
    "SYN-08": False,
    "SYN-09": False,
    "SYN-10": False,
    "SYN-11": False,
    "SYN-12": False,
}

MODEL_OUTPUTS_JSON = [
    '{"id": "SYN-01", "category": "cves", "escalate": true, "reason": "Active RCE advisory"}',
    '{"id": "SYN-02", "category": "vulnerabilities", "escalate": true, "reason": "Pre-auth SQLi patch"}',
    '{"id": "SYN-03", "category": "malware", "escalate": true, "reason": "New loader sample"}',
    '{"id": "SYN-04", "category": "data-breaches", "escalate": true, "reason": "Exposed customer store"}',
    '{"id": "SYN-05", "category": "other", "escalate": false, "reason": "Routine maintenance release"}',
    '{"id": "SYN-06", "category": "threat-intel", "escalate": true, "reason": "Mentions ransomware trends"}',
    '{"id": "SYN-07", "category": "campaigns", "escalate": true, "reason": "Describes phishing TTPs"}',
    '{"id": "SYN-08", "category": "other", "escalate": false, "reason": "Community meetup notes"}',
    '{"id": "SYN-09", "category": "other", "escalate": false, "reason": "Product UI changelog"}',
    '{"id": "SYN-10", "category": "research", "escalate": false, "reason": "Career interview post"}',
    '{"id": "SYN-11", "category": "other", "escalate": false, "reason": "Podcast announcement"}',
    '{"id": "SYN-12", "category": "other", "escalate": false, "reason": "Hiring update"}',
]


def parse_and_validate(raw_rows, expected_ids):
    parsed_by_id = {}
    for idx, raw in enumerate(raw_rows):
        obj = json.loads(raw)
        if not isinstance(obj, dict):
            raise ValueError(f"Row {idx} is not a JSON object")
        item_id = obj.get("id")
        if type(item_id) is not str or not item_id.strip():
            raise ValueError(f"Row {idx} is missing a valid string id")
        if item_id in parsed_by_id:
            raise ValueError(f"Duplicate id: {item_id}")
        if item_id not in expected_ids:
            raise ValueError(f"Unexpected id: {item_id}")
        if type(obj.get("escalate")) is not bool:
            raise ValueError(f"{item_id}: escalate must be a JSON boolean")
        category = obj.get("category")
        if type(category) is not str or category not in ALLOWED_CATEGORIES:
            raise ValueError(f"{item_id}: invalid category {category!r}")
        reason = obj.get("reason")
        if type(reason) is not str or not reason.strip():
            raise ValueError(f"{item_id}: reason must be a non-empty string")
        parsed_by_id[item_id] = obj

    missing = set(expected_ids) - set(parsed_by_id)
    if missing:
        raise ValueError(f"Missing expected ids: {sorted(missing)}")
    return parsed_by_id


rows = parse_and_validate(MODEL_OUTPUTS_JSON, set(EXPECTED))

tp = sum(1 for k, truth in EXPECTED.items() if truth and rows[k]["escalate"])
fp = sum(1 for k, truth in EXPECTED.items() if not truth and rows[k]["escalate"])
fn = sum(1 for k, truth in EXPECTED.items() if truth and not rows[k]["escalate"])
tn = sum(1 for k, truth in EXPECTED.items() if not truth and not rows[k]["escalate"])

precision = tp / (tp + fp)
recall = tp / (tp + fn)
fpr = fp / (fp + tn)

assert (tp, fp, fn, tn) == (4, 2, 1, 5)
assert round(precision, 3) == 0.667
assert round(recall, 3) == 0.800
assert round(fpr, 3) == 0.286

for bad_rows, label in [
    (['{"id": "SYN-01", "category": "cves", "escalate": "false", "reason": "text"}'], "string bool"),
    (['{"id": "SYN-01", "category": "cves", "escalate": 0, "reason": "text"}'], "int bool"),
    (['{"category": "cves", "escalate": true, "reason": "text"}'], "missing id"),
    (MODEL_OUTPUTS_JSON + [MODEL_OUTPUTS_JSON[0]], "duplicate id"),
    (MODEL_OUTPUTS_JSON[:-1], "missing expected id"),
]:
    try:
        parse_and_validate(bad_rows, set(EXPECTED))
    except ValueError:
        continue
    raise AssertionError(f"Expected failure for {label}")

print(f"Schema pass: {len(rows)}/{len(EXPECTED)} | TP={tp} FP={fp} FN={fn} TN={tn}")
print(f"Precision={precision:.3f} Recall={recall:.3f} FPR={fpr:.3f}")
```

Save that script as `eval_check.py` in a fresh temporary folder and run `python eval_check.py`. Every negative schema test fails cleanly with `ValueError`, all `12` synthetic rows pass JSON validation, and the metrics still expose three verdict errors (`Precision=0.667`, `Recall=0.800`, `FPR=0.286`).

## A controlled routing alternative

When missing an advisory costs far more than reviewing one extra item, relying on a bare `escalate: false` boolean is fragile. A safer pattern pairs deterministic intake signals with model output so an item is routed to `"escalate"`, `"drop"`, or `"manual_review"` whenever full-text bounds are exceeded or release-note cues appear.

```python
SECURITY_CUES = ("cve-", "auth", "bypass", "rce", "privilege", "sqli")


def route_item(row, full_text, max_chars=4500):
    if row["escalate"]:
        return "escalate"
    lowered = full_text.lower()
    if len(full_text) > max_chars or any(cue in lowered for cue in SECURITY_CUES):
        return "manual_review"
    return "drop"


assert route_item(rows["SYN-05"], "x" * 4600 + " auth bypass fix") == "manual_review"
assert route_item(rows["SYN-12"], "We are hiring two frontend engineers.") == "drop"
```

Adding that deterministic guardrail keeps `SYN-05` out of the silent-drop bucket while leaving `SYN-12` filtered out. Before changing a system prompt, truncation limit, or model version in any feed pipeline, keep a small labeled regression set next to your schema tests and block deployment whenever recall drops or false positives spike.
