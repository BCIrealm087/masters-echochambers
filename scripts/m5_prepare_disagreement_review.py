"""Prepare private coordinator and blinded reader worksheets for the M5 review."""
import argparse
from collections import Counter
import csv
import json
import os
from pathlib import Path

from m5_score_annotation import LABELS, SOURCES, read

FIELDS = ("alvo", "rotulo", "evidencia_alvo", "evidencia_critica",
          "fala_atribuida", "suficiencia_contexto", "incerteza")
REVIEW = ("rotulo_reavaliado", "trecho_decisivo", "motivo", "justificativa")


def write(path, fields, items):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(items)


def prepare(packet, submission_a, submission_b, output):
    headers, original = read(packet / "independente.tsv")
    readers = []
    for path in (submission_a, submission_b):
        fields, rows = read(path)
        if fields != headers or rows.keys() != original.keys():
            raise ValueError("Submission layout does not match the packet")
        for key, row in rows.items():
            if any(row[field] != original[key][field] for field in SOURCES):
                raise ValueError("Submission source fields do not match")
            if any(row[c+"_rotulo"].strip() not in LABELS for c in ("lula", "bolsonaro")):
                raise ValueError("Invalid candidate label")
        readers.append(rows)

    design = json.loads((packet / "crosswalk.json").read_text())
    authored = {r["packet_key"]:r["action_type"] for r in design["authored"]}
    amplified = {r["packet_key"] for r in design["amplified"]}
    challenges = {key:kind for kind, keys in design["challenge"].items() for key in keys}
    if set(authored) | amplified | set(challenges) != set(original):
        raise ValueError("Crosswalk does not match the packet")

    counts = Counter()
    cases = []
    for key, source in original.items():
        roles = []
        if key in amplified:
            roles.append("original republicado")
        if key in authored:
            roles.append({"tweeted":"publicação avulsa", "quoted":"comentário de citação",
                          "replied_to":"resposta"}[authored[key]])
        if key in challenges:
            roles.append("desafio")
        for candidate in ("lula", "bolsonaro"):
            before, after = (r[key][candidate+"_rotulo"].strip() for r in readers)
            if before == after:
                continue
            criticism = LABELS[2] in (before, after)
            # Put amplification first, with criticism disagreements before other labels.
            if key in amplified:
                priority = 1 if criticism else 2
            elif authored.get(key) == "replied_to" and candidate == "lula":
                priority = 3
            else:
                priority = 5 if key in challenges else 4
            row = dict(item=key, candidato=candidate, prioridade=priority,
                       canal="; ".join(roles), classe_desafio=challenges.get(key, ""),
                       **{field:source[field] for field in SOURCES})
            for prefix, reader in zip(("A","B"),readers):
                row.update({prefix+"_"+field:reader[key][candidate+"_"+field] for field in FIELDS})
            cases.append(row)
            for role in roles:
                counts[role,candidate] += 1

    cases.sort(key=lambda row: (row["prioridade"], row["candidato"], row["item"]))
    if len({(r["item"],r["candidato"]) for r in cases}) != len(cases):
        raise ValueError("Duplicate disagreement case")
    os.umask(0o077)
    output.mkdir(mode=0o700)
    base = ("item", "candidato", *SOURCES)
    write(output/"revisao_leitor.tsv", (*base,*REVIEW), cases)
    write(output/"revisao_coordenacao.tsv",
          ("prioridade","canal","classe_desafio",*base,
           *(f"{reader}_{field}" for reader in ("A","B") for field in FIELDS),
           "decisao_pos_discussao","motivo_consensual","justificativa","ajuste_manual"), cases)
    return dict(cases=len(cases), distinct_items=len({r["item"] for r in cases}),
                by_priority=dict(sorted(Counter(r["prioridade"] for r in cases).items())),
                by_channel_candidate=[dict(channel=k[0],candidate=k[1],cases=v)
                                      for k,v in sorted(counts.items())])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("packet","submission_a","submission_b","output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(prepare(args.packet,args.submission_a,args.submission_b,args.output),
                     indent=2, ensure_ascii=False))
