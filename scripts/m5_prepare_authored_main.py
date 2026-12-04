"""Build and verify the frozen main-study authored-criticism reader packet."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from zipfile import ZIP_DEFLATED, ZipFile

import duckdb

from m2_repost_coverage import rows
from m3_reference_score import atomic_json, digest
from m5_audit_later_writers import prior_packet_items
from m5_measure_text import TEMPLATE_MACRO
from m5_prepare_annotation import attach, write_packet
from m5_verify_text import retrieve


SEED = "20261204-m5-authored-main-v1"
INPUTS = {
    "channel-evidence.parquet": "53412ac990c6f6db438e3342e49f3636502a632aafa53575f72a76791259352a",
    "m3-discovery-freeze.json": "6842e82d34ad66cdb623531347f64f7f0b167be965f0689a4453080e034310ce",
    "m5-later-window-writers.json": "f6bf0e0e9ac0135a892e1d07712fcddea82ebe53a2f9d43628bf67c4c5eb7728",
    "m5-codebook-critica.md": "0fd7e0bca502307f4cb54e6ade296c99f07bbfdc14d9afb621207a0c2970a3d8",
    "m5-codebook-recheck-addendum.md": "76f6e8c59c346606abbe313e2b3b78c496cc05aab1996311310eb9cd998d8d5e",
}


def sample(db, later, development, prior_root):
    db.read_parquet(str(later)).create_view("later")
    db.read_parquet(str(development)).create_view("development")
    db.execute(TEMPLATE_MACRO)
    db.execute("CREATE TEMP TABLE prior(body VARCHAR)")
    db.executemany("INSERT INTO prior VALUES (?)",
                   [(text,) for text, _ in prior_packet_items(prior_root).values()])
    db.execute("""
        CREATE TEMP TABLE qualifying AS
        WITH bodies AS (
            SELECT DISTINCT body_digest FROM development
            WHERE attribution='attributed' AND body_digest IS NOT NULL
        ), templates AS (
            SELECT DISTINCT sha256(template_text(body)) AS template_digest FROM prior
        )
        SELECT e.post_id,e.text_id,e.sharer,e.writer,e.actor_group,e.action_type,e.membership,
               e.day::VARCHAR AS date,e.context_id,e.context_state,e.body_digest,
               (e.action_type='tweeted' OR e.context_state='context with writer and body') AS context_ok,
               b.body_digest IS NULL AND t.template_digest IS NULL AS duplicate_free
        FROM later e LEFT JOIN bodies b USING(body_digest) LEFT JOIN templates t USING(template_digest)
        WHERE e.actor_group IN ('0','3') AND e.disposition='available body'
          AND e.action_type IN ('tweeted','replied_to','quoted')
    """)
    db.execute("""
        CREATE TEMP TABLE writers AS
        SELECT actor_group,sharer,count(*) AS posts,
               count(*) FILTER (WHERE context_ok) AS context_posts,
               count(*) FILTER (WHERE duplicate_free) AS duplicate_free_posts
        FROM qualifying GROUP BY ALL
    """)
    db.execute("""
        CREATE TEMP TABLE selected AS
        SELECT *, count(*) OVER (PARTITION BY actor_group) AS frame_writers FROM writers
        QUALIFY row_number() OVER (PARTITION BY actor_group
          ORDER BY sha256(? || ':writer:' || actor_group || ':' || sharer),sharer)<=300
    """, [SEED])
    selected = db.execute("""
        SELECT q.*,s.posts,s.context_posts,s.duplicate_free_posts,s.frame_writers
        FROM qualifying q JOIN selected s USING(actor_group,sharer)
        QUALIFY row_number() OVER (PARTITION BY sharer
            ORDER BY sha256(? || ':post:' || sharer || ':' || post_id),post_id)=1
        ORDER BY actor_group,sharer
    """, [SEED])
    columns = [column[0] for column in selected.description]
    draws = [dict(zip(columns, row)) for row in selected.fetchall()]
    if Counter(row["actor_group"] for row in draws) != {"0":300, "3":300}:
        raise ValueError("Incomplete group allocations")
    frame = rows(db, """
        SELECT actor_group,count(*) AS writers,sum(posts) AS posts,
               count(*) FILTER (WHERE context_posts>0) AS context_writers,
               sum(context_posts) AS context_posts,
               count(*) FILTER (WHERE duplicate_free_posts>0) AS duplicate_free_writers,
               sum(duplicate_free_posts) AS duplicate_free_posts
        FROM writers GROUP BY ALL ORDER BY actor_group
    """)
    if [(r["writers"],r["posts"],r["context_writers"],r["context_posts"]) for r in frame] != [
        (105781,647117,102874,614825),(64498,400518,63546,383929)
    ]:
        raise ValueError("Writer frame disagrees with the frozen coverage audit")

    # Verify the SQL draw with an independent implementation of the frozen hashes.
    def rank(message, ident):
        return sha256(message.encode("utf-8")).digest(), ident

    all_writers = db.execute("SELECT actor_group,sharer FROM writers").fetchall()
    expected = {(group, writer) for group in ("0","3") for writer in sorted(
        (wid for side,wid in all_writers if side==group),
        key=lambda wid: rank(f"{SEED}:writer:{group}:{wid}",wid))[:300]}
    if expected != {(r["actor_group"],r["sharer"]) for r in draws}:
        raise ValueError("Writer hash draw did not reproduce")
    posts = {}
    for writer, post in db.execute("SELECT sharer,post_id FROM qualifying SEMI JOIN selected USING(sharer)").fetchall():
        candidate = rank(f"{SEED}:post:{writer}:{post}",post)
        posts[writer] = min(candidate, posts.get(writer,candidate))
    if any(r["post_id"] != posts[r["sharer"]][1] for r in draws):
        raise ValueError("Post hash draw did not reproduce")
    return draws, frame


def build(corpus, later, development, prior, destination):
    reports = Path(__file__).resolve().parents[1] / "docs" / "reports"
    paths = {name: later if name=="channel-evidence.parquet" else reports/name for name in INPUTS}
    if any(digest(path) != INPUTS[name] for name,path in paths.items()):
        raise ValueError("Input does not match the frozen protocol")
    if destination.exists():
        raise FileExistsError(destination)
    with duckdb.connect(config={"threads":4,"memory_limit":"8GB","temp_directory":"/tmp"}) as db:
        draws, frame = sample(db,later,development,prior)
    ids = {r[key] for r in draws for key in ("text_id","context_id") if r[key] is not None}
    raw = retrieve(corpus,ids)
    attach(draws,raw)
    for row in draws:
        writers = {int(r["author_id"]) for _,r in raw[row["text_id"]]
                   if r["author_id"] and r["author_id"].isdigit()}
        if (row["text_id"]!=row["post_id"] or row["kind"]!=row["action_type"]
                or writers!={row["writer"]} or row["writer"]!=row["sharer"]
                or (row["action_type"]!="tweeted" and row["context_ok"]!=(row["context"] is not None))):
            raise ValueError("Focal author, type or displayed context differs from the frozen evidence")
    key_for = {r["text_id"]:os.urandom(9).hex() for r in draws}
    if len(key_for)!=600 or len(set(key_for.values()))!=600:
        raise ValueError("Duplicate selection or packet key")
    ordered = sorted(draws,key=lambda r:key_for[r["text_id"]])
    counts = Counter((r["actor_group"],r["date"],r["action_type"],r["membership"]) for r in draws)
    with TemporaryDirectory(prefix=".authored-stage-",dir=destination.parent) as tmp:
        out = Path(tmp)
        names = []
        crosswalk = []
        for batch in range(6):
            subset = ordered[batch*100:(batch+1)*100]
            name = f"independente_lote_{batch+1:02}.tsv"
            write_packet(out/name,subset,key_for)
            with (out/name).open(newline="",encoding="utf-8") as stream:
                reader = csv.DictReader(stream,delimiter="\t")
                found = list(reader)
            if len(found)!=100 or len(reader.fieldnames)!=19 or any(
                    r["item"]!=key_for[src["text_id"]] or not r["texto_focal"] or
                    any(r[k] for k in reader.fieldnames[4:]) for r,src in zip(found,subset)):
                raise ValueError("Reader batch failed content or label-field check")
            names.append(name)
            for row in subset:
                metadata = {k:v for k,v in row.items() if k not in ("body","context","kind")}
                crosswalk.append(dict(metadata, packet_key=key_for[row["text_id"]],batch=batch+1,
                                      writer_probability=300/row["frame_writers"],
                                      post_probability=300/(row["frame_writers"]*row["posts"])))
        (out/"manual.md").write_bytes(paths["m5-codebook-critica.md"].read_bytes())
        (out/"adendo.md").write_bytes(paths["m5-codebook-recheck-addendum.md"].read_bytes())
        (out/"LEIA-ME.txt").write_text(
            "Leia manual.md e adendo.md. Preencha os seis lotes em ordem, em sua própria cópia, "
            "sem consultar a outra pessoa. Para cada item, registre os campos de Lula e Bolsonaro.\n"
            "Preserve a chave, os textos e a estrutura das colunas. Se usar planilha, importe "
            "todos os campos como texto simples e exporte como TSV UTF-8 com tabulação. "
            "Registre o tempo ativo apenas se houver medição confiável.\n"
            "Envie cada lote preenchido separadamente à coordenação e mantenha os arquivos privados.\n",
            encoding="utf-8")
        names.extend(("manual.md","adendo.md","LEIA-ME.txt"))
        with ZipFile(out/"authored-main-reader-files.zip","x",ZIP_DEFLATED) as archive:
            for name in names:
                archive.write(out/name,name)
        with ZipFile(out/"authored-main-reader-files.zip") as archive:
            if archive.namelist()!=names or archive.testzip() is not None:
                raise ValueError("Reader archive failed verification")
        atomic_json(out/"crosswalk.json",dict(items=crosswalk))
        body_counts = Counter(row["body_digest"] for row in draws)
        atomic_json(out/"manifest.json",dict(seed=SEED,input_sha256=INPUTS,
            protocol_sha256=digest(reports/"m5-authored-criticism-main-protocol.md"),
            development_evidence_sha256=digest(development),writer_frame=frame,
            sample_counts=[[*k,n] for k,n in sorted(counts.items())],
            batches=[100]*6,repeat_digest_clusters=sum(n>1 for n in body_counts.values()),
            verified_focal_posts=len(draws),raw_record_ids_requested=len(ids),
            sample_sensitivities={
                group:{flag:sum(r["actor_group"]==group and r[flag] for r in draws)
                       for flag in ("context_ok","duplicate_free")} for group in ("0","3")},
            batch_sha256={name:digest(out/name) for name in names}))
        out.rename(destination)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("corpus","later","development","prior","destination"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    began = perf_counter()
    build(args.corpus,args.later,args.development,args.prior,args.destination)
    print(f"Verified 600 focal posts in six private batches in {perf_counter()-began:.1f} seconds.")
