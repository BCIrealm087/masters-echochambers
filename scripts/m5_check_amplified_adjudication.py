"""Reconcile the coordinator's M19 exports and score the reported original labels."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path

from m5_score_annotation import LABELS, read, summarize


def load_export(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        result = {}
        for row in csv.DictReader(stream, delimiter="\t"):
            pair = (row["item"], row["target"])
            if pair in result or None in row or None in row.values():
                raise ValueError(f"Duplicate or malformed row in {path.name}")
            result[pair] = row
    return result


def check(packet, directory):
    metadata = {row["packet_key"]: row for row in
                json.loads((packet / "crosswalk.json").read_text())["items"]}
    expected = {}
    candidates = ("lula", "bolsonaro")
    for batch in range(1, 4):
        _, items = read(packet / f"independente_lote_{batch:02}.tsv")
        if len(items) != 90 or any(metadata[key]["batch"] != batch for key in items):
            raise ValueError("Invalid frozen batch membership")
        expected.update({(key,candidate):str(batch) for key in items for candidate in candidates})

    decisions = load_export(directory / "decisions.tsv")
    cases = load_export(directory / "case-index.tsv")
    outstanding = load_export(directory / "outstanding.tsv")
    if decisions.keys() != expected.keys() or len(expected) != 540:
        raise ValueError("Decisions do not cover the frozen packet")
    if cases.keys() != {pair for pair, row in decisions.items()
                        if row["original_A"] != row["original_B"]}:
        raise ValueError("Case index differs from original disagreements")
    if outstanding != {pair: row for pair,row in cases.items() if row["status"]=="unresolved"}:
        raise ValueError("Outstanding export differs from case index")

    readers = ({key:{} for key in metadata}, {key:{} for key in metadata})
    dispositions = {candidate: Counter() for candidate in candidates}
    for pair, row in decisions.items():
        key, candidate = pair
        if row["batch"] != expected[pair] or any(row[f"original_{n}"] not in LABELS for n in ("A","B")):
            raise ValueError("Invalid batch or original label")
        if pair in cases:
            case = cases[pair]
            if any(row[field] != case[field] for field in row.keys() & case.keys()):
                raise ValueError("Decisions and case index disagree")
            both_confirmed = case["confirm_A"] == case["confirm_B"] == "true"
            if row["status"] == "resolved":
                if not both_confirmed or row["final"] not in LABELS or case["closure"] != "confirmed":
                    raise ValueError("Resolved decision lacks a valid confirmed label")
            elif row["status"] != "unresolved" or row["final"] or both_confirmed:
                raise ValueError("Invalid unresolved decision")
        elif row["status"] != "agreed" or row["final"] != row["original_A"]:
            raise ValueError("Original agreement changed in decision export")
        dispositions[candidate][row["status"]] += 1
        dispositions[candidate]["unknown_final"] += not row["final"] or row["final"]==LABELS[3]
        for who, records in zip(("A","B"),readers):
            records[key][candidate+"_rotulo"] = row[f"original_{who}"]

    frames = {"balanced": set(metadata)}
    for sharing, band in sorted({(r["sharing"],r["band"]) for r in metadata.values()}):
        frames[f"{sharing} / {band}"] = {
            key for key,r in metadata.items() if (r["sharing"],r["band"])==(sharing,band)
        }
    return dict(label_order=LABELS, decisions=len(decisions), cases=len(cases), outstanding=len(outstanding),
                dispositions=dispositions,
                scores={name:{c:summarize(keys,c,readers,lambda k:metadata[k]["body_digest"])
                              for c in candidates} for name,keys in frames.items()})


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet",type=Path)
    parser.add_argument("exports",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(check(args.packet,args.exports),indent=2,ensure_ascii=False)+"\n")
