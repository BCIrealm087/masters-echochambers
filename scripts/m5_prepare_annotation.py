"""Build private, blinded M5 annotation packets and a shareable count manifest."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
import re

import duckdb

from m2_repost_coverage import rows
from m3_reference_score import atomic_json, digest
from m5_verify_text import clock, retrieve, seconds

SEED = "20261205"
AUTHORED = "action_type IN ('tweeted','replied_to','quoted')"
VISIBLE = "attribution='attributed' AND text_state IN ('available body','possible truncation')"


def sample(db, evidence, prior_ids=(), seed=SEED):
    db.read_parquet(str(evidence)).create_view("evidence")
    db.execute("CREATE TEMP TABLE prior_ids (text_id UBIGINT)")
    if prior_ids:
        db.executemany("INSERT INTO prior_ids VALUES (?)", [(key,) for key in prior_ids])
    db.execute("""
        CREATE TEMP TABLE prior_bodies AS
        SELECT DISTINCT body_digest FROM evidence JOIN prior_ids USING (text_id)
        WHERE body_digest IS NOT NULL
    """)
    db.execute(f"""
        CREATE TEMP TABLE authored AS SELECT * FROM evidence
        WHERE actor_group IN ('0','3') AND {AUTHORED}
          AND disposition='available body'
          AND text_id NOT IN (SELECT text_id FROM prior_ids)
          AND body_digest NOT IN (SELECT body_digest FROM prior_bodies);
        CREATE TEMP TABLE amplified AS
        SELECT text_id, min(post_id) FILTER (WHERE disposition='available body'
                   AND text_id NOT IN (SELECT text_id FROM prior_ids)
                   AND body_digest NOT IN (SELECT body_digest FROM prior_bodies)) AS representative,
               CASE WHEN bool_or(group_id=0) AND bool_or(group_id=3) THEN 'shared'
                    WHEN bool_or(group_id=0) THEN '0 only' ELSE '3 only' END AS sharing,
               CASE WHEN count(DISTINCT sharer)<10 THEN '1–9'
                    WHEN count(DISTINCT sharer)<100 THEN '10–99' ELSE '100+' END AS band,
               count(*) FILTER (WHERE group_id=0) AS events_0,
               count(*) FILTER (WHERE group_id=3) AS events_3
        FROM evidence WHERE action_type='confirmed repost' AND group_id IS NOT NULL
          AND resolution='unique author' AND sharer<>source_author
          AND text_id IS NOT NULL
        GROUP BY text_id HAVING bool_or(group_id IN (0,3));
        CREATE TEMP TABLE routine_authored AS
        WITH authors AS (
            SELECT actor_group,sharer,count(*) AS posts FROM authored GROUP BY ALL
        ), ranked AS (
            SELECT *,count(*) OVER (PARTITION BY actor_group) AS authors,
                row_number() OVER (PARTITION BY actor_group ORDER BY
                  sha256('{seed}:writer:' || sharer),sharer) AS rank FROM authors
        )
        SELECT a.post_id,a.text_id,a.actor_group,a.action_type,a.membership,a.day::VARCHAR AS date,
               a.sharer, ranked.authors, ranked.posts,
               least(authors,60)::DOUBLE/authors/posts AS inclusion_probability
        FROM authored a JOIN ranked USING (actor_group,sharer)
        WHERE ranked.rank<=60 QUALIFY row_number() OVER (PARTITION BY a.sharer
          ORDER BY sha256('{seed}:post:' || a.post_id), a.post_id)=1;
        CREATE TEMP TABLE routine_amplified AS
        SELECT *,count(*) OVER (PARTITION BY sharing,band) AS originals
        FROM amplified WHERE representative IS NOT NULL
        QUALIFY row_number() OVER (PARTITION BY sharing,band
          ORDER BY sha256('{seed}:original:' || text_id),text_id)<=10;
        CREATE TEMP TABLE routine_ids AS
        SELECT text_id FROM routine_authored UNION SELECT text_id FROM routine_amplified;
    """)
    authored = rows(db, "SELECT * FROM routine_authored ORDER BY post_id")
    amplified = rows(db, """SELECT *,least(originals,10)::DOUBLE/originals AS inclusion_probability
                            FROM routine_amplified ORDER BY text_id""")
    routine = rows(db, """
        SELECT post_id,text_id,context_id,context_state,body_digest,writer
        FROM evidence WHERE post_id IN (SELECT post_id FROM routine_authored
              UNION SELECT representative FROM routine_amplified) ORDER BY post_id
    """)
    pool = [] if prior_ids else rows(db, f"""
        WITH cases AS (
            SELECT post_id,text_id,context_id,context_state,body_digest,writer,
                   action_type, actor_group, disposition,
                   CASE WHEN action_type='confirmed repost' THEN 'amplified' ELSE 'authored' END AS role
            FROM evidence WHERE actor_group IN ('0','3') AND {VISIBLE}
              AND text_id NOT IN (SELECT text_id FROM routine_ids)
        ), distinct_cases AS (
            SELECT * FROM cases QUALIFY row_number() OVER (PARTITION BY text_id ORDER BY post_id)=1
        ), ranked AS (
            SELECT *,row_number() OVER (PARTITION BY role,action_type ORDER BY
              sha256('{seed}:development:' || text_id),post_id) AS position FROM distinct_cases
        ), classes AS (
            SELECT ranked.*, issue FROM ranked LEFT JOIN amplified USING(text_id)
            CROSS JOIN LATERAL (VALUES
              (CASE WHEN context_state='context record absent' THEN 'missing context' END),
              (CASE WHEN disposition='possible truncation' THEN 'possible truncation' END),
              (CASE WHEN action_type='quoted, replied_to' THEN 'combined references' END),
              (CASE WHEN role='amplified' AND coalesce(events_0+events_3,0)>=100 THEN 'high weight' END),
              (CASE WHEN action_type<>'quoted, replied_to' THEN 'screening' END)
            ) AS item(issue) WHERE issue IS NOT NULL
            QUALIFY row_number() OVER (PARTITION BY issue,role,action_type ORDER BY
              sha256('{seed}:pool:' || text_id),post_id)<=CASE WHEN issue='screening' THEN 80 ELSE 30 END
        )
        SELECT * FROM classes ORDER BY issue,position,text_id
    """)
    frame = rows(db, """
        SELECT sharing,band,count(*) AS originals,count(representative) AS available_originals,
               sum(events_0) AS events_0,sum(events_3) AS events_3,
               sum(events_0) FILTER (WHERE representative IS NULL) AS unavailable_events_0,
               sum(events_3) FILTER (WHERE representative IS NULL) AS unavailable_events_3
        FROM amplified GROUP BY ALL ORDER BY ALL
    """)
    losses = rows(db, """
        SELECT actor_group,disposition,count(*) AS events
        FROM evidence WHERE action_type='confirmed repost' AND actor_group IN ('0','3')
        GROUP BY ALL ORDER BY ALL
    """)
    return authored, amplified, routine, pool, frame, losses


def attach(records, raw):
    for row in records:
        source = [record for _, record in raw.get(row["text_id"], [])]
        bodies = {r["text"] for r in source if r["text"] and r["text"].strip()}
        if len(bodies) != 1:
            raise ValueError("Packet source body failed independent reconciliation")
        body = next(iter(bodies))
        if sha256(body.encode()).hexdigest() != row["body_digest"]:
            raise ValueError("Packet body does not match the coverage evidence")
        kinds = {r["type"] for r in source if r["type"]}
        kind = next(iter(kinds)) if len(kinds)==1 else None
        context = None
        if kind in ("quoted", "replied_to") and row["context_state"]=="context with writer and body":
            candidates = [r for _, r in raw.get(row["context_id"], [])]
            context_bodies = {r["text"] for r in candidates if r["text"] and r["text"].strip()}
            writers = {r["author_id"] for r in candidates if r["author_id"]}
            stamps = {seconds(r["created_at"]) for r in candidates if r["created_at"]}
            if (len(context_bodies)!=1 or len(writers)!=1 or
                    stamps!={clock(row["context_id"])} or row["context_id"]>=row["text_id"]):
                raise ValueError("Available context failed independent reconciliation")
            context = next(iter(context_bodies))
        row.update(body=body, kind=kind, context=context)


def development(pool, used):
    cues = {
        "attribution or rebuttal": r"\b(disseram|afirmou|alegou|segundo|mentira|desmentiu|chamou)\b|[\"“”]",
        "irony or ambiguous target": r"🙄|🤡|🤔|\b(sq[n]|aham|parabéns|genial|mito)\b",
    }

    def take(items, n):
        picked = []
        for row in items:
            if row["text_id"] not in used:
                used.add(row["text_id"])
                picked.append(row)
                if len(picked)==n:
                    break
        return picked

    challenge = {}
    for name in ("missing context","attribution or rebuttal","irony or ambiguous target",
                 "possible truncation","combined references","high weight"):
        items = (r for r in pool if r["issue"]==name or
                 (name in cues and r["issue"]=="screening" and re.search(cues[name],r["body"],re.I)))
        challenge[name] = take(items, 6)
    calibration = []
    for role in ("authored","amplified"):
        items = [r for r in pool if r["role"]==role and r["issue"]=="screening"]
        calibration.extend(take(sorted(items,key=lambda r: (r["position"],r["action_type"])),12))
    return calibration, challenge


def write_packet(path, records, key_for):
    def mask(text):
        handles = {"@lulaoficial":"[Lula]", "@jairbolsonaro":"[Jair Bolsonaro]"}
        return re.sub(r'https?://\S+|(?<![\w@])@[A-Za-z0-9_]+',
                      lambda match: '[link]' if match.group().startswith('http')
                      else handles.get(match.group().casefold(),'[perfil]'), text)

    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, delimiter="\t")
        writer.writerow(["item", "texto_focal", "tipo_contexto", "texto_contexto",
                         *[f"{candidate}_{field}" for candidate in ("lula","bolsonaro")
                           for field in ("alvo","rotulo","evidencia_alvo","evidencia_critica","fala_atribuida",
                                         "suficiencia_contexto","incerteza")], "tempo_segundos"])
        for row in sorted(records, key=lambda item:key_for[item["text_id"]]):
            context_kind = {"quoted":"mensagem citada","replied_to":"mensagem anterior",
                            "quoted, replied_to":"referências sem papéis confirmados"}.get(row["kind"],"sem contexto")
            if row["kind"] in ("quoted","replied_to") and row["context"] is None:
                context_kind += " indisponível"
            writer.writerow([key_for[row["text_id"]],mask(row["body"]),context_kind,
                             mask(row["context"] or ""), *[""]*15])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("corpus","coverage","work"):
        parser.add_argument(name,type=Path)
    parser.add_argument("--prior-packet", type=Path)
    args = parser.parse_args()
    prior_ids = set()
    if args.prior_packet:
        prior_ids = set(json.loads((args.prior_packet/"crosswalk.json").read_text())["keys"].values())
        if not prior_ids:
            raise ValueError("Prior packet crosswalk has no items")
    seed = "20261204-recheck" if prior_ids else SEED
    os.umask(0o077)
    args.work.mkdir(mode=0o700)
    evidence = args.coverage/"channel-evidence.parquet"
    summary = json.loads((args.coverage/"frame-summary.json").read_text())
    if summary["window"] != ["2022-10-16","2022-10-19"] or summary["frozen_actions"] != 6_800_676:
        raise ValueError("Expected the checked three-day discovery frame")
    with duckdb.connect(config={"threads":4, "memory_limit":"8GB",
                                "temp_directory":str(args.work/"spill")}) as db:
        authored, amplified, routine, pool, frame, losses = sample(db,evidence,prior_ids,seed)
    ids = {r[key] for r in routine+pool for key in ("text_id","context_id") if r[key] is not None}
    raw = retrieve(args.corpus,ids)
    attach(routine+pool,raw)
    routine_by_id = {r["text_id"]:r for r in routine}
    calibration, challenge = development(pool,set(routine_by_id))
    if prior_ids & routine_by_id.keys():
        raise ValueError("Prior focal item in fresh sample")
    independent = list(routine_by_id.values())+[r for items in challenge.values() for r in items]
    all_items = calibration+independent
    key_for = {r["text_id"]:os.urandom(9).hex() for r in all_items}
    if len(key_for)!=len(all_items) or len(set(key_for.values()))!=len(all_items):
        raise ValueError("Duplicate item or packet key")
    if calibration:
        write_packet(args.work/"calibracao.tsv",calibration,key_for)
    write_packet(args.work/"independente.tsv",independent,key_for)
    for records in (authored,amplified):
        for row in records:
            row["packet_key"]=key_for[row["text_id"]]
    shingles = {}
    for row in all_items:
        words = re.findall(r"\w+", row["body"].casefold())
        shingles[key_for[row["text_id"]]] = set(zip(words,words[1:],words[2:]))
    near = [[a,b] for a,b in combinations(shingles,2) if len(shingles[a])>=3 and len(shingles[b])>=3
            and len(shingles[a] & shingles[b])/len(shingles[a] | shingles[b])>=0.8]
    atomic_json(args.work/"crosswalk.json",dict(authored=authored,amplified=amplified,
        near_duplicate_pairs=near,
        challenge={name:[key_for[r["text_id"]] for r in items] for name,items in challenge.items()},
        keys={key:ident for ident,key in key_for.items()}))
    counts = Counter((r["actor_group"],r["date"],r["action_type"],r["membership"]) for r in authored)
    amplified_counts = Counter((r["sharing"],r["band"]) for r in amplified)
    routine_bodies = [sha256(r["body"].strip().casefold().encode()).hexdigest() for r in routine_by_id.values()]
    codebook = Path(__file__).resolve().parents[1]/"docs/reports/m5-codebook-critica.md"
    (args.work/"manual.md").write_text(codebook.read_text(), encoding="utf-8")
    if prior_ids:
        clarifications = codebook.with_name("m5-codebook-recheck-addendum.md")
        (args.work/"adendo.md").write_text(clarifications.read_text(), encoding="utf-8")
    start_note = ("Leia manual.md e adendo.md antes de preencher independente.tsv.\n" if prior_ids else
                  "Leia manual.md e trabalhe primeiro com calibracao.tsv. Após a calibração, "
                  "registre a versão revisada do manual antes de distribuir independente.tsv.\n")
    (args.work/"LEIA-ME.txt").write_text(
        start_note +
        "Cada pessoa deve trabalhar em sua própria cópia e preencher os campos para ambos "
        "os candidatos. Preserve o texto e a chave do item. Importe todas as colunas como "
        "texto simples, sem interpretar fórmulas. Registre o tempo ativo em segundos.\n"
        "Entregue a cópia preenchida separadamente. Mantenha os materiais em armazenamento "
        "privado. crosswalk.json contém metadados reservados à coordenação.\n",
        encoding="utf-8")
    atomic_json(args.work/"manifest.json",dict(seed=seed,excluded_prior_focal_ids=len(prior_ids),
        addendum_sha256=digest(clarifications) if prior_ids else None,codebook_sha256=digest(codebook),
        coverage_evidence_sha256=digest(evidence),inputs=summary["inputs"],authored=len(authored),
        amplified=len(amplified),routine_unique=len(routine_by_id),routine_exact_repeats=len(routine_bodies)-len(set(routine_bodies)),
        near_duplicate_pairs=len(near),calibration=len(calibration),challenge={name:len(items) for name,items in challenge.items()},
        independent_unique=len(independent),amplified_frame=frame,repost_attrition=losses,
        realized_authored=[[*k,n] for k,n in sorted(counts.items())],
        realized_amplified=[[*k,n] for k,n in sorted(amplified_counts.items())]))


if __name__=="__main__":
    main()
