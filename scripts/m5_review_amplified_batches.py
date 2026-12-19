"""Validate the amplified returns and prepare agreement and discussion files."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path

from m5_prepare_disagreement_review import FIELDS, write
from m5_score_annotation import LABELS, SOURCES, read, summarize


def review(packet, output):
    items = json.loads((packet / "crosswalk.json").read_text())["items"]
    metadata = {row["packet_key"]: row for row in items}
    manifest = json.loads((packet / "manifest.json").read_text())
    later = manifest.get("design") == "amplified-later-v1"
    sizes = (100,) * 6 if later else (90,) * 3
    baseline = {}
    readers = {name: {} for name in ("A", "B")}
    for batch, size in enumerate(sizes, start=1):
        stem = f"independente_lote_{batch:02}"
        header, source = read(packet / f"{stem}.tsv")
        if len(source) != size or source.keys() & baseline.keys():
            raise ValueError(f"Lote {batch}: quadro original inválido")
        baseline.update(source)
        for name, ratings in readers.items():
            fields, submitted = read(packet / "respostas" / f"{stem}_voluntario_{name}.tsv")
            if fields != header or submitted.keys() != source.keys():
                raise ValueError(f"Lote {batch}, leitor {name}: colunas ou chaves divergentes")
            for key, row in submitted.items():
                if any(row[field] != source[key][field] for field in SOURCES):
                    raise ValueError(f"Lote {batch}, leitor {name}: texto ou contexto alterado")
                if any(row[c + "_rotulo"].strip() not in LABELS for c in ("lula", "bolsonaro")):
                    raise ValueError(f"Lote {batch}, leitor {name}: rótulo vazio ou inválido")
            ratings.update(submitted)

    if baseline.keys() != metadata.keys() or len(items) != sum(sizes):
        raise ValueError("Crosswalk incompatível com os lotes")
    probability = [row for row in items if not row.get("certainty", False)]
    cells = Counter((row["sharing"], row["band"]) for row in probability)
    expected = ({(row["sharing"], row["band"]): row["draw"] for row in manifest["allocation"]}
                if later else {cell:30 for cell in cells})
    if len(cells) != 9 or cells != expected or (later and len(probability)!=540):
        raise ValueError("Alocação incompatível com o protocolo")
    paired = tuple(readers.values())
    frames = {"evaluation" if later else "balanced": set(baseline)}
    if later:
        frames["certainty"] = {key for key,row in metadata.items() if row["certainty"]}
        frames["probability"] = set(baseline) - frames["certainty"]
    for sharing, band in sorted(cells):
        frames[f"{sharing} / {band}"] = {
            key for key, row in metadata.items() if (row["sharing"], row["band"]) == (sharing, band)
            and not row.get("certainty", False)
        }
    scores = {
        frame: {candidate: summarize(keys, candidate, paired, lambda key: metadata[key]["body_digest"])
                for candidate in ("lula", "bolsonaro")}
        for frame, keys in frames.items()
    }
    cases = []
    for key, source in baseline.items():
        for candidate in ("lula", "bolsonaro"):
            prefix = candidate + "_"
            if paired[0][key][prefix+"rotulo"].strip() == paired[1][key][prefix+"rotulo"].strip():
                continue
            row = dict(item=key, candidato=candidate, lote=metadata[key]["batch"],
                       **{field: source[field] for field in SOURCES})
            for name, ratings in readers.items():
                row.update({name+"_"+field: ratings[key][prefix+field] for field in FIELDS})
            cases.append(row)

    output.mkdir(mode=0o700)
    write(output / "adjudicacao.tsv", ("lote","item","candidato",*SOURCES,
          *(name+"_"+field for name in readers for field in FIELDS),
          "decisao_conjunta","justificativa","confirmacao_A","confirmacao_B"), cases)
    (output / "concordancia.json").write_text(json.dumps(
        dict(label_order=LABELS,scores=scores,disagreements=len(cases)),
        ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    review(args.packet,args.output)
