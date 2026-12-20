"""Verify later-window annotation returns and estimate registered group contrasts."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from math import sqrt
from pathlib import Path
from statistics import NormalDist, variance

from m5_check_amplified_adjudication import load_export
from m5_score_annotation import LABELS, SOURCES, metrics, read, summarize

CANDIDATES = ("lula", "bolsonaro")
GROUPS = (0, 3)
Z = NormalDist().inv_cdf(1 - .0125 / 2)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_coordinator_sheet(sheet, cases):
    """Match the rationale export without inferring who supplied its confirmations."""
    with sheet.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    records = {(row["item"], row["candidato"]): row for row in rows}
    require(len(records) == len(rows) and records.keys() == cases.keys(),
            "Coordinator sheet does not cover the original case index")
    counts = Counter()
    for key, row in records.items():
        case = cases[key]
        require(None not in row and None not in row.values(), "Malformed coordinator row")
        for returned, original in (("status", "status"), ("decision", "final"),
                                   ("proposal", "proposal_version"),
                                   ("decision_version", "decision_version")):
            require(row[returned] == case[original], "Coordinator decision mismatch")
        require(bool(row["rationale"].strip()), "Missing coordinator rationale")
        for who in ("A", "B"):
            review = json.loads(row[f"model_{who}"])
            require(review["version"] == row["proposal"]
                    and review["label"] == case[f"verification_label_{who}"]
                    and isinstance(review["confirm"], bool)
                    and review["confirm"] == (case[f"confirmation_{who}"] == "true"),
                    "Coordinator confirmation record mismatch")
        counts[row["status"]] += 1
    return dict(counts, sha256=hashlib.sha256(sheet.read_bytes()).hexdigest(),
                human_confirmation_provenance="unverified")


def verify(packet, metadata, manifest, reader_dir, adjudication_dir):
    sources = {}
    for batch in range(1, 7):
        path = packet / f"independente_lote_{batch:02}.tsv"
        headers, rows = read(path)
        require(hashlib.sha256(path.read_bytes()).hexdigest()
                == manifest["reader_file_sha256"][path.name], "Frozen batch hash mismatch")
        require(len(rows) == 100 and not (rows.keys() & sources.keys()) and all(
            metadata[key]["batch"] == batch for key in rows), "Frozen batch mismatch")
        sources.update(rows)
    require(sources.keys() == metadata.keys(), "Crosswalk keys differ from packet")

    readers = {}
    annotations = {}
    for who in ("A", "B"):
        path = reader_dir / f"independent-{who.lower()}.tsv"
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream, delimiter="\t")
            rows = list(reader)
            require(reader.fieldnames == ["id", *headers[1:-1]], "Reader header mismatch")
        records = {row["id"]: row for row in rows}
        require(len(rows) == len(records) and records.keys() == sources.keys(),
                "Reader keys differ from packet")
        counts = Counter()
        for key, row in records.items():
            require(None not in row and None not in row.values(), "Malformed reader TSV")
            require(all(row[field] == sources[key][field] for field in SOURCES),
                    "Reader source fields differ from frozen packet")
            for candidate in CANDIDATES:
                label = row[candidate + "_rotulo"]
                require(label in LABELS, "Invalid reader label")
                for needed, field in ((LABELS[2], "evidencia_critica"),
                                      (LABELS[3], "incerteza")):
                    if label == needed:
                        counts[candidate + "_missing_" + field] += (
                            row[candidate + "_" + field].strip() in ("", "não se aplica", "—"))
        annotations[who] = dict(items=len(rows), labels=2 * len(rows), **counts)
        readers[who] = records

    decisions = load_export(adjudication_dir / "decisions.tsv")
    cases = load_export(adjudication_dir / "case-index.tsv")
    outstanding = load_export(adjudication_dir / "outstanding.tsv")
    require(decisions.keys() == {(k, c) for k in sources for c in CANDIDATES},
            "Decision coverage mismatch")
    require(cases.keys() == {pair for pair, row in decisions.items()
                             if row["original_A"] != row["original_B"]}, "Case index mismatch")
    require(outstanding == {pair: row for pair, row in cases.items()
                            if row["status"] == "unresolved"}, "Outstanding export mismatch")
    dispositions = {c: Counter() for c in CANDIDATES}
    for (key, candidate), row in decisions.items():
        require(row["batch"] == str(metadata[key]["batch"]) and all(
            row[f"original_{who}"] == records[key][candidate + "_rotulo"]
            for who, records in readers.items()), "Decision originals or batch mismatch")
        status = row["status"]
        if (key, candidate) in cases:
            case = cases[key, candidate]
            require(all(row[field] == case[field] for field in row.keys() & case.keys()),
                    "Decision and case-index mismatch")
            confirmed = case["confirmation_A"] == case["confirmation_B"] == "true"
            require(all(case["confirmation_" + who] in ("true", "false") for who in readers),
                    "Invalid confirmation")
            if status == "resolved":
                require(confirmed and case["closure"] == "confirmed"
                        and row["final"] in LABELS and row["final"] == case["proposal"],
                        "Invalid jointly confirmed decision")
            else:
                require(status == "unresolved" and not confirmed and not row["final"],
                        "Invalid unresolved row")
        else:
            require(status == "agreed" and row["final"] == row["original_A"],
                    "Original agreement changed")
        dispositions[candidate][status] += 1
        dispositions[candidate]["unknown_final"] += row["final"] in ("", LABELS[3])
    return readers, decisions, dispositions, annotations


def weights(row, group, measure, fresh=True):
    events = row[f"{'a' if fresh else 'e'}{group}"]
    return int(events > 0) if measure == "originals" else events


def compare(rows, labels, allocation, totals, measure, outside_certainty):
    rows = [r for r in rows if not (outside_certainty and r["certainty"])]
    labels = [labels[r["packet_key"]] for r in rows]
    strata = defaultdict(list)
    for index, row in enumerate(rows):
        if not row["certainty"]:
            strata[row["sharing"], row["band"]].append(index)
    groups = {}
    influences = {}
    for group in GROUPS:
        raw = [weights(r, group, measure) for r in rows]
        adjusted = [w / r["inclusion_probability"] for w, r in zip(raw, rows)]
        full, fresh = totals[group]
        coverage = fresh / full
        unknown = [label in ("", LABELS[3]) for label in labels]
        positive = [label == LABELS[2] for label in labels]
        determinate = [not u for u in unknown]
        upper = [p or u for p, u in zip(positive, unknown)]
        groups[group] = dict(full=full, fresh=fresh, outside_fresh=1 - coverage,
                             determinate_coverage=sum(w for w, d in zip(adjusted, determinate) if d)
                             / sum(adjusted))
        influences[group] = {}
        for name, outcome, denominator, scale, offset in (
            ("determinate", positive, determinate, 1, 0),
            ("fresh_lower", positive, [True] * len(rows), 1, 0),
            ("fresh_upper", upper, [True] * len(rows), 1, 0),
            ("full_lower", positive, [True] * len(rows), coverage, 0),
            ("full_upper", upper, [True] * len(rows), coverage, 1 - coverage),
        ):
            selected = [w for w, eligible in zip(adjusted, denominator) if eligible]
            total = sum(selected)
            groups[group][name] = None
            if total:
                ratio = sum(w for w, y in zip(adjusted, outcome) if y) / total
                groups[group][name] = scale * ratio + offset
                influences[group][name] = [scale * w * (y - ratio * d) / total
                                           for w, y, d in zip(raw, outcome, denominator)]
            if name in ("determinate", "fresh_lower"):
                groups[group][name + "_effective_n"] = (
                    total**2 / sum(w**2 for w in selected) if total else None)

    contrasts = {}
    for name, other in (("determinate", "determinate"),
                        ("fresh_lower", "fresh_upper"), ("fresh_upper", "fresh_lower"),
                        ("full_lower", "full_upper"), ("full_upper", "full_lower")):
        if name not in influences[0] or other not in influences[3]:
            contrasts[name] = None
            continue
        delta = groups[0][name] - groups[3][other]
        left, right = influences[0][name], influences[3][other]
        sampling_variance = 0
        for cell, indices in strata.items():
            population, draw = allocation[cell]
            sampling_variance += (population**2 * (1 - draw / population) / draw
                                  * variance(left[i] - right[i] for i in indices))
        se = sqrt(sampling_variance)
        contrasts[name] = dict(estimate=delta, se=se, interval=[delta - Z*se, delta + Z*se])
    return dict(groups=groups, contrasts=contrasts)


def analyze(packet, reader_dir, adjudication_dir, coordinator_sheet=None,
            human_confirmations_verified=False):
    manifest = json.loads((packet / "manifest.json").read_text())
    rows = json.loads((packet / "crosswalk.json").read_text())["items"]
    metadata = {r["packet_key"]: r for r in rows}
    allocation = {(r["sharing"], r["band"]): (r["population"], r["draw"])
                  for r in manifest["allocation"]}
    counts = Counter((r["sharing"], r["band"]) for r in rows if not r["certainty"])
    require(len(rows) == len(metadata) == 600 and len(allocation) == 9
            and sum(r["certainty"] for r in rows) == 60
            and counts == {k: n for k, (_, n) in allocation.items()},
            "Frozen allocation mismatch")
    for r in rows:
        population, draw = (1, 1) if r["certainty"] else allocation[r["sharing"], r["band"]]
        require(r["inclusion_probability"] == draw / population, "Invalid inclusion probability")
    readers, decisions, dispositions, checks = verify(
        packet, metadata, manifest, reader_dir, adjudication_dir)
    result = dict(
        verification=checks, dispositions=dispositions, agreement={}, estimates={},
        allocation=manifest["allocation"], label_order=LABELS,
        input_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in [packet / "manifest.json", packet / "crosswalk.json",
                                *reader_dir.glob("independent-*.tsv"),
                                *(adjudication_dir / name for name in
                                  ("decisions.tsv", "case-index.tsv", "outstanding.tsv"))]})
    require(coordinator_sheet is not None or not human_confirmations_verified,
            "Pooling requires a verified coordinator sheet")
    if coordinator_sheet is not None:
        verification = verify_coordinator_sheet(
            coordinator_sheet, load_export(adjudication_dir / "case-index.tsv"))
        if human_confirmations_verified:
            verification["human_confirmation_provenance"] = "confirmed by researcher"
        result["coordinator_verification"] = verification
    for candidate in CANDIDATES:
        field = candidate + "_rotulo"
        reader_labels = {who: {k: r[field] for k, r in data.items()}
                         for who, data in readers.items()}
        agreement = summarize(metadata, candidate, tuple(readers.values()),
                              lambda key: metadata[key]["body_digest"])
        agreement["strata"] = {}
        for name in ("certainty", "probability"):
            agreement["strata"][name] = metrics([
                tuple(labels[key] for labels in reader_labels.values())
                for key, row in metadata.items() if row["certainty"] == (name == "certainty")])
        agreement["event_weight"] = {}
        for group in GROUPS:
            weight = {name: 0.0 for name in ("sample_total", "sample_disputed", "sample_unresolved",
                                              "weighted_total", "weighted_disputed", "weighted_unresolved")}
            for key, row in metadata.items():
                w = weights(row, group, "events")
                status = decisions[key, candidate]["status"]
                for prefix, value in (("sample", w), ("weighted", w / row["inclusion_probability"])):
                    weight[prefix + "_total"] += value
                    weight[prefix + "_disputed"] += value * (status != "agreed")
                    weight[prefix + "_unresolved"] += value * (status == "unresolved")
            agreement["event_weight"][group] = weight
        agreement["gate_pass"] = (agreement["positive_union"] >= 20
                                  and (agreement["positive_agreement"] or 0) >= .80
                                  and (agreement["negative_agreement"] or 0) >= .80)
        result["agreement"][candidate] = agreement
        result["estimates"][candidate] = {}
        if agreement["gate_pass"] and human_confirmations_verified:
            reader_labels["pooled"] = {key: decisions[key, candidate]["final"]
                                       for key in metadata}
        for who, labels in reader_labels.items():
            result["estimates"][candidate][who] = {}
            for measure in ("originals", "events"):
                analyses = {}
                for outside in (False, True):
                    totals = {}
                    for g in GROUPS:
                        totals[g] = tuple(
                            manifest["denominators"][f"{'fresh_' if fresh else ''}{measure}_{g}"]
                            - sum(weights(r, g, measure, fresh)
                                  for r in rows if outside and r["certainty"])
                            for fresh in (False, True))
                    analyses["outside_certainty" if outside else "all"] = compare(
                        rows, labels, allocation, totals, measure, outside)
                result["estimates"][candidate][who][measure] = analyses
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("packet", "reader_dir", "adjudication_dir", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--coordinator-sheet", type=Path)
    parser.add_argument("--human-confirmations-verified", action="store_true",
                        help="Use only after verifying both readers personally confirmed the resolutions")
    args = parser.parse_args()
    result = analyze(args.packet, args.reader_dir, args.adjudication_dir,
                     args.coordinator_sheet, args.human_confirmations_verified)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
