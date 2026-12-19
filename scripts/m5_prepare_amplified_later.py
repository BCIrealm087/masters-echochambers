"""Build the frozen later-window amplified evaluation and coordinator packets."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from math import isclose
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from zipfile import ZIP_DEFLATED, ZipFile

import duckdb

from m3_reference_score import atomic_json, digest
from m5_plan_amplified_later import plan
from m5_prepare_amplified_reliability import ADDENDUM, MANUAL, PINNED, REPORTS
from m5_prepare_annotation import attach, write_packet
from m5_verify_text import retrieve

SEED = "20261218-m5-amplified-later-v1"
PROTOCOL = "m5-amplified-later-protocol.md"
PLANNING = "m5-amplified-later-planning.json"

READER = """# Instruções para os leitores

Este pacote contém seis lotes de 100 originais republicados. Leia manual.md e adendo.md antes de começar. A tarefa é julgar a contribuição de quem escreveu o original. Nas respostas e citações, use o contexto para identificar quem expressa a avaliação e a quem ela se dirige.

1. Preencha sua própria cópia dos seis lotes, na ordem indicada. Registre os campos para Lula e Bolsonaro em cada item. Use Indeterminado e explique a dúvida quando as evidências forem insuficientes.
2. Preserve chaves, textos e colunas. Importe como texto simples e exporte em TSV UTF-8. Registre o tempo em segundos apenas se tiver uma medição confiável.
3. Envie cada lote separadamente à coordenação. Use a letra que a coordenação atribuiu a você. Por exemplo, independente_lote_01_voluntario_A.tsv para o primeiro lote do leitor A.
4. Conclua sua leitura antes de discutir itens com a outra pessoa. Mantenha os arquivos em armazenamento privado.
"""

COORDINATOR = """# Instruções para a coordenação

A avaliação mede a crítica expressa por quem escreveu cada original republicado. Consulte protocolo.md para as regras congeladas, incluindo a verificação de concordância antes de qualquer decisão conjunta.

1. Encaminhe o ZIP dos leitores a cada pessoa, atribuindo as letras A e B. Cada leitor preenche sua própria cópia dos seis lotes. Guarde o ZIP da coordenação e o crosswalk em armazenamento privado.
2. Preserve as entregas originais. Na pasta extraída, crie a pasta respostas e coloque nela cópias dos 12 TSVs. Use os nomes independente_lote_01_voluntario_A.tsv até independente_lote_06_voluntario_A.tsv, e os seis nomes correspondentes com B.
3. Na pasta extraída, execute o comando abaixo com Python 3 e a biblioteca padrão. Escolha uma pasta nova para a saída.

    python3 scripts/m5_review_amplified_batches.py . revisao

A validação confere chaves, rótulos, textos, contexto e colunas. Se houver erro na exportação, preserve a entrega e peça uma nova cópia que mantenha os julgamentos independentes. Guarde revisao/concordancia.json antes da discussão. A planilha revisao/adjudicacao.tsv lista as divergências e preserva os rótulos originais.

Na discussão, use as regras congeladas. Registre a decisão, a justificativa e a confirmação de cada leitor. Se faltar acordo ou confirmação, deixe a decisão vazia e registre o motivo. Devolva os originais independentes e uma cópia separada da planilha de adjudicação. Mantenha o protocolo e o manifesto para reproduzir a análise. O crosswalk contém identificadores e pesos privados.
"""


def same_values(left, right):
    if isinstance(left, dict):
        return isinstance(right, dict) and left.keys()==right.keys() and all(
            same_values(value,right[key]) for key,value in left.items())
    if isinstance(left, list):
        return isinstance(right,list) and len(left)==len(right) and all(
            same_values(a,b) for a,b in zip(left,right))
    if isinstance(left,float):
        return isclose(left,right,rel_tol=1e-10,abs_tol=1e-12)
    return left==right


def draw(db, discovery, later, prior):
    frozen = json.loads((REPORTS/PLANNING).read_text())
    rebuilt = plan(db,discovery,later,prior,rebuilt=True)
    evidence = rebuilt["refreshed_audit"].pop("evidence_sha256")
    pinned_evidence = frozen["refreshed_audit"].pop("evidence_sha256")
    if not same_values(rebuilt,frozen):
        raise ValueError("Rebuilt planning results differ from the frozen frame")
    selected_option = next(o for o in frozen["options"] if o["name"]=="variance allocation 600")
    allocation = selected_option["allocation"]
    quotas = {(r["sharing"],r["band"]):r["draw"] for r in allocation}
    db.execute("CREATE TEMP TABLE quotas(sharing VARCHAR,band VARCHAR,n INTEGER,N_population INTEGER)")
    db.executemany("INSERT INTO quotas VALUES (?,?,?,?)",
                   [(r["sharing"],r["band"],r["draw"],r["population"]) for r in allocation])
    db.execute("""
        CREATE TEMP TABLE drawn AS
        SELECT s.*,true AS certainty,1.0 AS inclusion_probability
        FROM sources s SEMI JOIN certainty USING(text_id)
        UNION ALL
        SELECT s.*,false AS certainty,q.n::DOUBLE/q.N_population AS inclusion_probability
        FROM sources s ANTI JOIN certainty USING(text_id) JOIN quotas q USING(sharing,band)
        WHERE s.fresh
        QUALIFY row_number() OVER(PARTITION BY sharing,band
          ORDER BY sha256(? || ':original:' || text_id),text_id)<=q.n
    """,[SEED])
    selection = db.execute("""
        WITH representatives AS MATERIALIZED (
            SELECT e.text_id,min(e.post_id) AS post_id
            FROM eligible e SEMI JOIN drawn d ON e.text_id=d.text_id
            WHERE e.group_id IN (0,3) AND e.disposition='available body'
            GROUP BY e.text_id
        )
        SELECT d.text_id,d.sharing,d.band,d.certainty,d.inclusion_probability,
               d.e0,d.e3,d.a0,d.a3,d.audience,d.body_digest,
               e.post_id,e.context_id,e.context_state,e.writer,e.text_kind
        FROM representatives r JOIN drawn d ON d.text_id=r.text_id
        JOIN eligible e ON e.post_id=r.post_id
        ORDER BY d.text_id
    """)
    fields = [col[0] for col in selection.description]
    items = [dict(zip(fields,row)) for row in selection.fetchall()]
    if len(items)!=600 or len({r["text_id"] for r in items})!=600:
        raise ValueError("Draw has the wrong number of originals")
    if Counter((r["sharing"],r["band"]) for r in items if not r["certainty"])!=quotas:
        raise ValueError("Draw does not match quotas")

    fresh = db.execute("SELECT text_id,sharing,band,a0,a3 FROM sources WHERE fresh").fetchall()
    certain = set()
    for index in (3,4):
        ranked = sorted((row for row in fresh if row[index]>0),key=lambda row:(-row[index],row[0]))
        certain.update(r[0] for r in ranked[:30])
    if len(certain)!=60 or certain!={r["text_id"] for r in items if r["certainty"]}:
        raise ValueError("Certainty selection did not reproduce")
    population = defaultdict(list)
    for ident,sharing,band,_,_ in fresh:
        if ident not in certain:
            population[sharing,band].append(ident)
    expected = {
        ident for cell,ids in population.items()
        for ident in sorted(ids,key=lambda n:(sha256(f"{SEED}:original:{n}".encode()).digest(),n))[:quotas[cell]]
    }
    if expected!={r["text_id"] for r in items if not r["certainty"]}:
        raise ValueError("Probability draw did not reproduce")
    return items,dict(evidence_sha256=evidence,previous_evidence_sha256=pinned_evidence,
                      allocation=allocation,denominators=frozen["denominators"],certainty=frozen["certainty"])


def archive(stage, filename, files):
    with ZipFile(stage/filename,"x",ZIP_DEFLATED) as z:
        for source,name in files:
            z.write(source,name)
    with ZipFile(stage/filename) as z:
        if z.namelist()!=[name for _,name in files] or z.testzip() is not None:
            raise ValueError("ZIP verification failed")


def build(corpus, discovery, later, prior, output):
    if output.exists():
        raise FileExistsError(output)
    if any(digest(REPORTS/name)!=expected for name,expected in PINNED.items()):
        raise ValueError("Frozen source audit or instructions changed")
    with duckdb.connect(config={"threads":4,"memory_limit":"8GB"}) as db:
        items, manifest = draw(db,discovery,later,prior)

    ids = {r[field] for r in items for field in ("text_id","context_id") if r[field] is not None}
    raw = retrieve(corpus,ids)
    attach(items,raw)
    for row in items:
        writers = {int(record["author_id"]) for _,record in raw[row["text_id"]]
                   if record["author_id"] and record["author_id"].isdigit()}
        if writers!={row["writer"]} or row["kind"]!=row["text_kind"]:
            raise ValueError("Source writer or type failed independent verification")
    keys = {r["text_id"]:os.urandom(9).hex() for r in items}
    if len(set(keys.values()))!=600:
        raise ValueError("Duplicate opaque keys")
    ordered = sorted(items,key=lambda r:keys[r["text_id"]])
    with TemporaryDirectory(prefix=".amplified-later-",dir=output.parent) as directory:
        stage = Path(directory)
        (stage/"LEIA-ME.md").write_text(READER,encoding="utf-8")
        (stage/"LEIA-ME-coordenacao.md").write_text(COORDINATOR,encoding="utf-8")
        for target,source in (("manual.md",MANUAL),("adendo.md",ADDENDUM),("protocolo.md",PROTOCOL)):
            (stage/target).write_bytes((REPORTS/source).read_bytes())
        names = ["manual.md","adendo.md"]
        crosswalk = []
        for index in range(6):
            batch = ordered[index*100:(index+1)*100]
            name = f"independente_lote_{index+1:02}.tsv"
            write_packet(stage/name,batch,keys)
            with (stage/name).open(newline="",encoding="utf-8") as stream:
                reader = csv.DictReader(stream,delimiter="\t")
                rows = list(reader)
            if len(rows)!=100 or len(reader.fieldnames)!=19 or any(
                    r["item"]!=keys[src["text_id"]] or not r["texto_focal"]
                    or any(r[k] for k in reader.fieldnames[4:]) for r,src in zip(rows,batch)):
                raise ValueError("Reader batch failed verification")
            names.append(name)
            for row in batch:
                metadata = {k:v for k,v in row.items() if k not in ("body","context","kind")}
                crosswalk.append(dict(metadata,packet_key=keys[row["text_id"]],batch=index+1))
        atomic_json(stage/"crosswalk.json",dict(items=crosswalk))
        repeats = Counter(r["body_digest"] for r in items)
        manifest.update(design="amplified-later-v1",seed=SEED,batches=[100]*6,
                        protocol_sha256=digest(REPORTS/PROTOCOL),planning_sha256=digest(REPORTS/PLANNING),
                        raw_requested_ids=len(ids),displayed_contexts=sum(r["context"] is not None for r in items),
                        repeat_digest_clusters=sum(n>1 for n in repeats.values()),
                        reader_file_sha256={n:digest(stage/n) for n in ["LEIA-ME.md",*names]})
        atomic_json(stage/"manifest.json",manifest)
        common = [(stage/n,n) for n in names]
        archive(stage,"amplified-later-reader-files.zip",[(stage/"LEIA-ME.md","LEIA-ME.md"),*common])
        modules = ("m5_review_amplified_batches.py","m5_score_annotation.py","m5_prepare_disagreement_review.py")
        archive(stage,"amplified-later-coordinator-files.zip",[
            (stage/"LEIA-ME-coordenacao.md","LEIA-ME.md"),*common,
            *((stage/n,n) for n in ("protocolo.md","manifest.json","crosswalk.json")),
            *((Path(__file__).parent/n,"scripts/"+n) for n in modules)])
        stage.rename(output)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("corpus","discovery","later","prior","output"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    start = perf_counter()
    build(args.corpus,args.discovery,args.later,args.prior,args.output)
    print(f"Built and verified both private archives in {perf_counter()-start:.1f} seconds.")
