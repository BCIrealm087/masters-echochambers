"""Score the independent criticism pilot and emit only aggregate statistics."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import random


LABELS = ("Alvo ausente", "Alvo presente, sem crítica própria",
          "Crítica própria", "Indeterminado")
SOURCES = ("texto_focal", "tipo_contexto", "texto_contexto")


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        fields = reader.fieldnames
        result = {}
        for row in reader:
            if None in row or None in row.values() or row["item"] in result:
                raise ValueError("Malformed TSV or duplicate key")
            result[row["item"]] = row
        return fields, result


def metrics(pairs):
    count = Counter(pairs)
    n = sum(count.values())
    margins = Counter()
    for (a, b), freq in count.items():
        margins[a] += freq
        margins[b] += freq
    expected = (sum(k * (2*n-k) for k in margins.values()) / (2*n*(2*n-1))) if n else 0
    agree = sum(count[label,label] for label in LABELS)
    both = count[LABELS[2],LABELS[2]]
    definite = [(a,b) for a,b in pairs if LABELS[3] not in (a,b)]
    positives = sum(LABELS[2] in (a,b) for a,b in definite)
    neither = len(definite)-positives
    discordant = positives-both
    return dict(n=n, exact=agree/n if n else None,
                alpha=1-(1-agree/n)/expected if expected else None,
                positive_union=positives, positive_union_all=sum(LABELS[2] in pair for pair in pairs),
                definite_pairs=len(definite),
                positive_agreement=2*both/(2*both+discordant) if positives else None,
                negative_agreement=2*neither/(2*neither+discordant) if 2*neither+discordant else None,
                indeterminate_a=sum(a==LABELS[3] for a,b in pairs),
                indeterminate_b=sum(b==LABELS[3] for a,b in pairs),
                confusion=[[count[a,b] for b in LABELS] for a in LABELS])


def summarize(keys, candidate, readers, root):
    clusters = {}
    for key in sorted(keys):
        pair = tuple(reader[key][candidate+"_rotulo"].strip() for reader in readers)
        clusters.setdefault(root(key), []).append(pair)
    blocks = list(clusters.values())
    result = metrics([pair for block in blocks for pair in block])
    result["clusters"] = len(blocks)
    rng = random.Random(20261205)
    samples = [metrics([pair for block in rng.choices(blocks, k=len(blocks))
                        for pair in block]) for _ in range(2000)]
    result["bootstrap_95"] = {}
    for name in ("alpha","positive_agreement","negative_agreement"):
        values = sorted(s[name] for s in samples if s[name] is not None)
        result["bootstrap_95"][name] = (
            [values[int(.025*(len(values)-1))], values[int(.975*(len(values)-1))]]
            if values else None)
    return result


def score(packet, paths):
    headers, original = read(packet/"independente.tsv")
    readers = []
    for path in paths:
        fields, rows = read(path)
        if fields != headers or rows.keys() != original.keys():
            raise ValueError("Reader submission does not match packet layout")
        for key, row in rows.items():
            if any(row[field] != original[key][field] for field in SOURCES):
                raise ValueError("Reader source fields differ from packet")
            if any(row[c+"_rotulo"].strip() not in LABELS for c in ("lula","bolsonaro")):
                raise ValueError("Invalid candidate label")
        readers.append(rows)
    design = json.loads((packet/"crosswalk.json").read_text())
    authored = {r["packet_key"] for r in design["authored"]}
    amplified = {r["packet_key"] for r in design["amplified"]}
    challenge = {key for keys in design["challenge"].values() for key in keys}
    assert authored | amplified | challenge == set(original)
    assert not ((authored | amplified) & challenge)
    groups = dict(routine=authored | amplified, authored=authored, amplified=amplified,
                  challenge=challenge)
    for kind in ("tweeted","replied_to","quoted"):
        groups[kind] = {r["packet_key"] for r in design["authored"] if r["action_type"]==kind}
    parent = {key:key for key in original}

    def root(k):
        while k != parent[k]:
            k = parent[k]
        return k

    for a,b in design["near_duplicate_pairs"]:
        if a in parent and b in parent:
            parent[root(a)] = root(b)
    results = {name:{candidate:summarize(keys,candidate,readers,root)
                     for candidate in ("lula","bolsonaro")} for name,keys in groups.items()}
    return dict(label_order=LABELS, scores=results,
                timed_items=[sum(bool(row["tempo_segundos"].strip()) for row in reader.values())
                             for reader in readers])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("packet", "reader_a", "reader_b", "output"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(score(args.packet, (args.reader_a, args.reader_b)), indent=2) + "\n")
