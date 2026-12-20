"""Build the frozen, blinded original-post reliability packet."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from zipfile import ZipFile, ZIP_DEFLATED

import duckdb

from m3_reference_score import atomic_json, digest
from m5_audit_amplified_sources import audit
from m5_prepare_annotation import attach, write_packet
from m5_verify_text import retrieve

SEED = "20261215-m5-amplified-reliability-v1"
REPORTS = Path(__file__).resolve().parents[1] / "docs" / "reports"
PROTOCOL = "m5-amplified-reliability-protocol.md"
MANUAL = "m5-codebook-critica.md"
ADDENDUM = "m5-codebook-recheck-addendum.md"
AUDIT = "m5-amplified-source-audit.json"
PINNED = {
    AUDIT: "26f928ad1e6ca36691aa37f2342f79c88f4b6ca28aad4674391ab4cbe3b75ee3",
    MANUAL: "0fd7e0bca502307f4cb54e6ade296c99f07bbfdc14d9afb621207a0c2970a3d8",
    ADDENDUM: "76f6e8c59c346606abbe313e2b3b78c496cc05aab1996311310eb9cd998d8d5e",
}


def draw(db, discovery, later, prior, *, rebuilt=False):
    archived = json.loads((REPORTS / AUDIT).read_text())
    # Run discovery last so the temporary tables hold that window at return.
    checked = audit(db, {"later": later, "discovery": discovery}, prior)
    if rebuilt:
        checked["evidence_sha256"] = archived["evidence_sha256"]
    if checked != archived:
        raise ValueError("Source audit failed to reproduce")
    db.execute("""
        CREATE TEMP TABLE selected AS
        SELECT *, count(*) OVER (PARTITION BY sharing,band) AS fresh_cell
        FROM sources WHERE fresh
        QUALIFY row_number() OVER (PARTITION BY sharing,band
                 ORDER BY sha256(? || ':original:' || text_id),text_id)<=30
    """, [SEED])
    selection = db.execute("""
        WITH representatives AS MATERIALIZED (
            SELECT e.text_id,min(e.post_id) AS post_id
            FROM eligible e SEMI JOIN selected s ON e.text_id=s.text_id
            WHERE e.group_id IN (0,3) AND e.disposition='available body'
            GROUP BY e.text_id
        )
        SELECT s.text_id,s.sharing,s.band,s.fresh_cell,s.e0,s.e3,s.audience,s.body_digest,
               e.post_id,e.context_id,e.context_state,e.writer,e.text_kind
        FROM representatives r JOIN selected s ON s.text_id=r.text_id
        JOIN eligible e ON e.post_id=r.post_id
        ORDER BY s.text_id
    """)
    fields = [c[0] for c in selection.description]
    items = [dict(zip(fields,r)) for r in selection.fetchall()]
    counts = Counter((r["sharing"],r["band"]) for r in items)
    if len(counts)!=9 or set(counts.values())!={30}:
        raise ValueError("Incomplete selection")
    cells = defaultdict(list)
    for sharing,band,ident in db.execute("SELECT sharing,band,text_id FROM sources WHERE fresh").fetchall():
        cells[sharing,band].append(ident)
    expected = {
        ident for ids in cells.values()
        for ident in sorted(ids,key=lambda n:(sha256(f"{SEED}:original:{n}".encode()).digest(),n))[:30]
    }
    if expected!={row["text_id"] for row in items}:
        raise ValueError("Independent hash selection verification failed")
    return items, archived["evidence_sha256"]


def build(corpus, discovery, later, prior, output):
    if output.exists():
        raise FileExistsError(output)
    if any(digest(REPORTS/name)!=expected for name,expected in PINNED.items()):
        raise ValueError("Frozen audit or annotation instructions changed")
    with duckdb.connect(config={"threads":4,"memory_limit":"8GB"}) as db:
        items, evidence = draw(db,discovery,later,prior)
    ids = {r[field] for r in items for field in ("text_id","context_id") if r[field] is not None}
    raw = retrieve(corpus,ids)
    attach(items,raw)
    for row in items:
        source = [record for _,record in raw[row["text_id"]]]
        writers = {int(r["author_id"]) for r in source if r["author_id"] and r["author_id"].isdigit()}
        if writers!={row["writer"]} or row["kind"]!=row["text_kind"]:
            raise ValueError("Source writer or type failed private verification")
    keys = {r["text_id"]:os.urandom(9).hex() for r in items}
    if len(set(keys.values()))!=270:
        raise ValueError("Duplicate opaque keys")
    ordered = sorted(items,key=lambda r:keys[r["text_id"]])
    with TemporaryDirectory(prefix=".amplified-stage-",dir=output.parent) as directory:
        stage = Path(directory)
        names = []
        crosswalk = []
        for index in range(3):
            batch = ordered[index*90:(index+1)*90]
            name = f"independente_lote_{index+1:02}.tsv"
            write_packet(stage/name,batch,keys)
            with (stage/name).open(newline="",encoding="utf-8") as stream:
                reader = csv.DictReader(stream,delimiter="\t")
                rows = list(reader)
            if len(rows)!=90 or len(reader.fieldnames)!=19 or any(
                    row["item"]!=keys[src["text_id"]] or not row["texto_focal"]
                    or any(row[k] for k in reader.fieldnames[4:]) for row,src in zip(rows,batch)):
                raise ValueError("Reader batch failed verification")
            names.append(name)
            for item in batch:
                metadata = {k:v for k,v in item.items() if k not in ("body","context","kind")}
                crosswalk.append(dict(metadata,packet_key=keys[item["text_id"]],batch=index+1,
                                      inclusion_probability=30/item["fresh_cell"]))
        atomic_json(stage/"crosswalk.json",dict(items=crosswalk))
        for target, source in (("manual.md",MANUAL),("adendo.md",ADDENDUM)):
            (stage/target).write_bytes((REPORTS/source).read_bytes())
        (stage/"LEIA-ME.txt").write_text(
            "Leia manual.md e adendo.md. Preencha sua própria cópia dos três lotes em ordem. "
            "Avalie a contribuição de quem escreveu o texto original. Registre uma decisão "
            "para Lula e outra para Bolsonaro, sem consultar as respostas da outra pessoa.\n"
            "Preserve a chave, os textos e as colunas. Importe tudo como texto simples e "
            "exporte em TSV UTF-8. Registre o tempo ativo somente se tiver medição confiável.\n"
            "Envie os lotes preenchidos separadamente à coordenação e mantenha os arquivos privados.\n",
            encoding="utf-8")
        names.extend(("manual.md","adendo.md","LEIA-ME.txt"))
        with ZipFile(stage/"amplified-reliability-reader-files.zip","x",ZIP_DEFLATED) as z:
            for name in names:
                z.write(stage/name,name)
        with ZipFile(stage/"amplified-reliability-reader-files.zip") as z:
            if z.namelist()!=names or z.testzip() is not None:
                raise ValueError("ZIP verification failed")
        counts = Counter((r["sharing"],r["band"],r["fresh_cell"]) for r in items)
        body_counts = Counter(r["body_digest"] for r in items)
        atomic_json(stage/"manifest.json",dict(
            seed=SEED, protocol_sha256=digest(REPORTS/PROTOCOL), pinned_sha256=PINNED,
            evidence_sha256=evidence, originals=270,batches=[90,90,90],
            raw_requested_ids=len(ids),displayed_contexts=sum(r["context"] is not None for r in items),
            repeat_digest_clusters=sum(n>1 for n in body_counts.values()),
            allocation=[dict(sharing=k[0],band=k[1],fresh=k[2],sample=n)
                        for k,n in sorted(counts.items())],
            reader_file_sha256={n:digest(stage/n) for n in names}))
        stage.rename(output)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("corpus","discovery","later","prior","output"):
        parser.add_argument(arg,type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    began = perf_counter()
    build(args.corpus,args.discovery,args.later,args.prior,args.output)
    print(f"Verified 270 originals in three blinded batches in {perf_counter()-began:.1f} seconds.")
