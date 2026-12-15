"""Validate the frozen authored batches and score independent agreement."""
import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path

from m5_prepare_disagreement_review import FIELDS, write
from m5_score_annotation import LABELS, SOURCES, read, summarize

CANDIDATES = ("lula", "bolsonaro")
ENUMS = {
    "alvo": {"explícito", "inferível", "ausente", "incerto"},
    "rotulo": set(LABELS),
    "fala_atribuida": {"citada/relatada", "rebatida", "adotada", "não se aplica"},
    "suficiencia_contexto": {"dispensável", "usado e suficiente", "necessário e insuficiente"},
}


def score_batches(packet, output):
    design = json.loads((packet / "crosswalk.json").read_text())["items"]
    metadata = {r["packet_key"]: r for r in design}
    original = {}
    readers = {reader: {} for reader in ("A", "B")}
    for batch in range(1, 7):
        stem = f"independente_lote_{batch:02}"
        headers, baseline = read(packet / f"{stem}.tsv")
        if len(baseline) != 100 or baseline.keys() & original.keys():
            raise ValueError("Invalid frozen batch membership")
        original.update(baseline)
        for reader, merged in readers.items():
            fields, submitted = read(packet / "submissions" / f"{stem}_voluntario_{reader}.tsv")
            if fields != headers or submitted.keys() != baseline.keys():
                raise ValueError(f"Batch {batch}, reader {reader}: schema or keys differ")
            for key, row in submitted.items():
                if any(row[field] != baseline[key][field] for field in SOURCES):
                    raise ValueError(f"Batch {batch}, reader {reader}: source fields differ")
            merged.update(submitted)
    if original.keys() != metadata.keys() or len(metadata) != 600:
        raise ValueError("Crosswalk differs from frozen batches")
    if Counter(r["actor_group"] for r in design) != {"0":300,"3":300}:
        raise ValueError("Unexpected writer allocation")

    checks = {}
    for reader, data in readers.items():
        flags = Counter()
        for row in data.values():
            for candidate in CANDIDATES:
                prefix = candidate + "_"
                label = row[prefix+"rotulo"].strip()
                if label not in LABELS:
                    raise ValueError(f"Invalid rating for reader {reader}")
                for field, values in ENUMS.items():
                    if row[prefix+field].strip() not in values:
                        flags["invalid_"+field] += 1
                flags["missing_criticism_evidence"] += label==LABELS[2] and not row[prefix+"evidencia_critica"].strip()
                flags["missing_uncertainty"] += label==LABELS[3] and not row[prefix+"incerteza"].strip()
        checks[reader] = dict(flags, timed_posts=sum(bool(r["tempo_segundos"].strip()) for r in data.values()))

    frames = {"authored": set(original)}
    for kind in ("tweeted","replied_to","quoted"):
        frames[kind] = {key for key,r in metadata.items() if r["action_type"]==kind}
    pairs = tuple(readers.values())
    scores = {
        name: {candidate:summarize(keys,candidate,pairs,lambda k: metadata[k]["body_digest"])
               for candidate in CANDIDATES}
        for name,keys in frames.items()
    }
    disagreements = []
    for key, source in original.items():
        for candidate in CANDIDATES:
            prefix = candidate + "_"
            if pairs[0][key][prefix+"rotulo"].strip()==pairs[1][key][prefix+"rotulo"].strip():
                continue
            row = dict(item=key, candidato=candidate, lote=metadata[key]["batch"],
                       **{field:source[field] for field in SOURCES})
            for reader, data in readers.items():
                row.update({reader+"_"+field:data[key][prefix+field] for field in FIELDS})
            disagreements.append(row)

    os.umask(0o077)
    output.mkdir(mode=0o700,exist_ok=True)
    fields = ("lote","item","candidato",*SOURCES,
              *(reader+"_"+field for reader in readers for field in FIELDS),
              "decisao_conjunta","justificativa","confirmacao_A","confirmacao_B")
    write(output/"adjudicacao.tsv",fields,disagreements)
    result = dict(posts=len(original), labels_per_reader=2*len(original), label_order=LABELS,
                  field_checks=checks, scores=scores,
                  disagreements_by_candidate=dict(Counter(row["candidato"] for row in disagreements)))
    print(json.dumps(result,indent=2,ensure_ascii=False))


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    score_batches(args.packet,args.output)
