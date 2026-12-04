"""Compute provisional label agreement when a recheck export inserts empty fields."""
import argparse
import csv
from itertools import combinations
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from m5_score_annotation import LABELS, SOURCES, read, score

TARGETS = {"explícito", "inferível", "ausente", "incerto"}


def recover_labels(row, width):
    """Require a unique label pair across all blank-field-only alignments."""
    if len(row) < width:
        raise ValueError("Row has missing fields")
    empty = [i for i in range(4, len(row)) if not row[i].strip()]
    labels = set()
    for drop in combinations(empty, len(row) - width):
        aligned = [value.strip() for i, value in enumerate(row) if i not in drop]
        if aligned[4] in TARGETS and aligned[11] in TARGETS:
            pair = aligned[5], aligned[12]
            if all(label in LABELS for label in pair):
                labels.add(pair)
    if len(labels) != 1:
        raise ValueError("Candidate labels are ambiguous after blank-field alignment")
    return labels.pop()


def provisional(packet, a_path, b_path):
    headers, base = read(packet / "independente.tsv")
    a_headers, a = read(a_path)
    with b_path.open(newline="", encoding="utf-8-sig") as stream:
        b_headers, *b = csv.reader(stream, delimiter="\t")
    if (a_headers != headers or b_headers != headers or set(a) != set(base)
            or len(b) != len(base) or {row[0] for row in b} != set(base)):
        raise ValueError("Recheck headers or keys differ from the packet")
    if any(a[key][field] != row[field] for key, row in base.items() for field in SOURCES):
        raise ValueError("Reader A source fields differ from the packet")

    recovered = {}
    changed = set()
    for row in b:
        key = row[0]
        if row[:4] != [key, *(base[key][field] for field in SOURCES)]:
            changed.add(key)
        else:
            recovered[key] = recover_labels(row, len(headers))

    design = json.loads((packet / "crosswalk.json").read_text())
    for frame in ("authored", "amplified"):
        design[frame] = [row for row in design[frame] if row["packet_key"] not in changed]
    design["challenge"] = {
        name: [key for key in keys if key not in changed]
        for name, keys in design["challenge"].items()
    }
    with TemporaryDirectory() as directory:
        scratch = Path(directory)
        for name, items in (("independente.tsv", base), ("a.tsv", a), ("b.tsv", base)):
            with (scratch / name).open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=headers, delimiter="\t")
                writer.writeheader()
                for key in recovered:
                    row = items[key].copy()
                    if name == "b.tsv":
                        row["lula_rotulo"], row["bolsonaro_rotulo"] = recovered[key]
                    writer.writerow(row)
        (scratch / "crosswalk.json").write_text(json.dumps(design))
        result = score(scratch, (scratch / "a.tsv", scratch / "b.tsv"))
    del result["timed_items"]
    return dict(result, provisional=True, excluded_changed_text=len(changed),
                reader_b_malformed_rows=sum(len(row) != len(headers) for row in b))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("packet", "reader_a", "reader_b", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = provisional(args.packet, args.reader_a, args.reader_b)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
