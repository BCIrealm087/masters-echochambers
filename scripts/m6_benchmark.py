"""Benchmark matched pre-cutoff models on October 19–21 development reposts."""
import argparse
import csv
import re
from pathlib import Path
from time import perf_counter

import duckdb
import numpy as np

from m3_reference_score import atomic_json, digest
from m4_item_overlap import verify_inputs

TOPICS = (
    r"\b(economia|inflação|emprego|salário|gasolina)\b",
    r"\b(auxílio|fome|pobreza|bolsa família)\b",
    r"\b(corrupção|lava jato|petrolão|mensalão)\b",
    r"\b(igreja|religião|pastor|evangélico|cristão)\b",
    r"\b(saúde|vacina|covid|pandemia)\b",
    r"\b(urna|urnas|eleição|eleições|tse|voto)\b",
)
STANCE = (r"#(foralula|lulanão|lulanunca)\b", r"#(forabolsonaro|bolsonaronão|bolsonaronunca)\b")
SEED = "m6-development-v1"
CUTOFF = 1666148400  # 2022-10-19 00:00 America/Sao_Paulo


def prepare(db, corpus, evidence, train, dev, accounts, labels, size, representation, unigram_control=False):
    verify_inputs(train, accounts, labels, False)
    verify_inputs(dev, accounts, labels, True)
    db.register("groups", {"account": np.load(accounts), "label": np.load(labels)})
    db.execute("CREATE TABLE history AS SELECT * FROM read_parquet(?) WHERE sharer<>author AND author IS NOT NULL AND membership<>'unknown'", [str(train)])
    db.execute("""
        CREATE TABLE authored AS
        SELECT writer AS account,text_id,body_digest,template_digest,membership
        FROM read_parquet(?) WHERE day BETWEEN DATE '2022-10-16' AND DATE '2022-10-18'
          AND action_type IN ('tweeted','replied_to','quoted') AND disposition='available body'
    """, [str(evidence)])
    # The archive stores neighboring São Paulo dates in one filename partition.
    folders = ("query_lula", "query_bolsonaro")
    files = [str(p) for f in folders for p in (corpus / "tweets" / f).glob("*.parquet")
             if "2022_10_16" <= p.stem[-10:] <= "2022_10_21"]
    db.execute("""
        CREATE TABLE bodies AS
        SELECT a.account,a.text_id,a.template_digest,a.membership,min(t.text) AS body
        FROM read_parquet(?) t JOIN authored a ON try_cast(t.id AS UBIGINT)=a.text_id
             AND try_cast(t.author_id AS UBIGINT)=a.account AND sha256(t.text)=a.body_digest
        GROUP BY ALL
    """, [files])
    coverage = db.execute("""
        SELECT (SELECT count(*) FROM authored),count(*),count(DISTINCT account) FROM bodies
    """).fetchone()
    expressions = [f"regexp_matches(lower(body), '{pattern}')::INT" for pattern in (*TOPICS, *STANCE)]
    db.execute("""
        CREATE TABLE controls AS SELECT account,count(*) AS posts,
               avg((membership='Lula only')::INT) AS lula, avg((membership='both')::INT) AS both,
    """ + ",".join(f"avg({v}) AS f{i}" for i,v in enumerate(expressions)) + """
        FROM bodies GROUP BY account
    """)
    db.execute("""
        CREATE TABLE vocab AS SELECT template_digest,
            row_number() OVER(ORDER BY authors DESC,template_digest)-1 AS slot
        FROM (SELECT template_digest,count(DISTINCT account) AS authors FROM bodies
              GROUP BY template_digest HAVING authors>=2) ORDER BY slot LIMIT 256;
        CREATE TABLE authors AS SELECT author AS account,count(*) AS popularity
            FROM history GROUP BY author;
    """)
    db.execute("""
        CREATE TABLE cohort AS
        SELECT e.day,e.post_id,e.membership,e.action_second,e.sharer,e.author,e.target,
               g.label, a.account IS NOT NULL AS known,
               coalesce(p.posts>=3 AND q.posts>=3,false) AS profiles
        FROM read_parquet(?) e JOIN groups g ON g.account=e.sharer
        LEFT JOIN authors a ON e.author=a.account
        LEFT JOIN controls p ON p.account=e.sharer
        LEFT JOIN controls q ON q.account=e.author
        WHERE e.sharer<>e.author AND e.author IS NOT NULL AND e.membership<>'unknown'
          AND e.day BETWEEN DATE '2022-10-19' AND DATE '2022-10-21'
    """, [str(dev)])
    cohort = db.execute("""
        SELECT day::VARCHAR,membership,count(*),count(*) FILTER(WHERE known),
               count(*) FILTER(WHERE known AND profiles)
        FROM cohort GROUP BY ALL ORDER BY 1,2
    """).fetchall()
    db.execute("""
        CREATE TABLE sample AS SELECT *,day=DATE '2022-10-21' AS test
        FROM cohort WHERE known AND profiles
        QUALIFY row_number() OVER(PARTITION BY test ORDER BY sha256(? || post_id::VARCHAR),post_id)<=?
    """, [SEED, size])
    if representation == "template":
        db.execute("CREATE TABLE repertoire AS SELECT DISTINCT account,slot FROM bodies JOIN vocab USING(template_digest)")
    else:
        db.execute(r"""
            CREATE TABLE phrases AS
            WITH terms AS (
                SELECT account, regexp_extract_all(
                    regexp_replace(lower(body), 'https?://[^ ]+|@[a-z0-9_]+', ' ', 'g'),
                    '[#]?[\p{L}\p{M}]{2,}') AS tokens
                FROM bodies WHERE account IN (SELECT account FROM authors UNION SELECT sharer FROM sample)
            )
            SELECT DISTINCT account, tokens[i] || ' ' || tokens[i+1] AS phrase
            FROM terms, unnest(range(1, len(tokens))) AS idx(i)
            WHERE NOT regexp_matches(tokens[i] || ' ' || tokens[i+1], 'lula|bolsonaro')
        """)
        db.execute("""
            CREATE TABLE phrase_vocab AS
            SELECT phrase,row_number() OVER(ORDER BY authors DESC,phrase)-1 AS slot
            FROM (SELECT phrase,count(*) AS authors FROM phrases SEMI JOIN authors USING(account)
                  GROUP BY phrase HAVING authors>=2)
            ORDER BY slot LIMIT 256;
            CREATE TABLE repertoire AS SELECT account,slot FROM phrases JOIN phrase_vocab USING(phrase)
        """)
    if unigram_control:
        db.execute(r"""
            CREATE TABLE words AS
            SELECT DISTINCT account, unnest(regexp_extract_all(
                regexp_replace(lower(body), 'https?://[^ ]+|@[a-z0-9_]+', ' ', 'g'),
                '[#]?[\p{L}\p{M}]{2,}')) AS word
            FROM bodies WHERE account IN (SELECT account FROM authors UNION SELECT sharer FROM sample);
            CREATE TABLE word_vocab AS
            SELECT word,row_number() OVER(ORDER BY authors DESC,word)-1 AS slot
            FROM (SELECT word,count(*) AS authors FROM words SEMI JOIN authors USING(account)
                  GROUP BY word HAVING authors>=2)
            ORDER BY slot LIMIT 256;
            CREATE TABLE unigrams AS SELECT account,slot FROM words JOIN word_vocab USING(word);
        """)
    return coverage, cohort


def profiles(db, unigram_control):
    data = db.execute("""
        SELECT a.account,coalesce(g.label,-1) AS label,coalesce(a.popularity,0) AS popularity,
               coalesce(c.posts,0) AS posts, c.* EXCLUDE(account,posts)
        FROM (SELECT account,popularity FROM authors UNION ALL
              SELECT DISTINCT sharer,0 FROM sample WHERE sharer NOT IN(SELECT account FROM authors)) a
        LEFT JOIN controls c USING(account) LEFT JOIN groups g USING(account)
        ORDER BY account
    """).fetchnumpy()
    accounts = data["account"]
    covariates = np.column_stack([np.ma.filled(data[k],0) for k in ("lula","both",*(f"f{i}" for i in range(8)))])
    # The omitted collection category is the residual share.
    covariates = np.column_stack([1-covariates[:,0]-covariates[:,1], covariates])
    covariates[data["posts"]==0] = 0
    repertoire = profile_matrix(db, accounts, "repertoire")
    unigrams = profile_matrix(db, accounts, "unigrams") if unigram_control else None
    return accounts, data, covariates, repertoire, unigrams


def profile_matrix(db, accounts, table):
    matrix = np.zeros((len(accounts),256),dtype=np.float32)
    pairs = db.execute(f"""
        SELECT r.account,r.slot FROM {table} r WHERE account IN
        (SELECT account FROM authors UNION SELECT sharer FROM sample)
    """).fetchnumpy()
    matrix[np.searchsorted(accounts,pairs["account"]),pairs["slot"]] = 1
    matrix /= np.maximum(np.linalg.norm(matrix,axis=1,keepdims=True),1)
    return matrix


def history_mass(popularity, context, own, past_index, past_weight, same):
    """M3 smoothing and group tilt on the complete set of previously seen authors."""
    mask = np.ones(len(popularity), dtype=bool)
    if own is not None:
        mask[own] = False
    uniform = 1 / mask.sum()
    global_prior = (popularity + uniform) / (popularity[mask].sum() + 1)
    mass = 100 * (context + 100 * global_prior) / (context[mask].sum() + 100)
    mass[past_index] += past_weight
    mass[~mask] = 0
    mass[same] *= np.exp(2)
    return mass


def verify():
    from m3_prediction import author_distributions
    risk = [1, 2, 3, 4]
    pop, ctx, labels = [4, 6, 3, 8], [2, 2, 1, 3], [0, 0, 3, 3]
    history = [(2, CUTOFF-86400), (3, CUTOFF-43200)]
    for sharer in (1, 5):
        *_, reference = author_distributions(
            risk,dict(zip(risk,pop)),dict(zip(risk,ctx)),history,
            dict(zip(risk+[5],labels+[0])),sharer,CUTOFF,100,100,1,2)
        mass = history_mass(np.array(pop),np.array(ctx),0 if sharer==1 else None,
                            [1,2],np.exp2([-1,-.5]),np.array(labels)==0)
        np.testing.assert_allclose(mass/mass.sum(),[reference.get(a,0) for a in risk],atol=1e-12)


def score(db, unigram_control=False):
    accounts, data, controls, repertoire, unigrams = profiles(db, unigram_control)
    support = np.flatnonzero(data["popularity"]>0)
    support_ids = accounts[support]
    sampled = db.execute("SELECT * FROM sample ORDER BY test,post_id").fetchnumpy()
    context_counts = {}
    for context in set(sampled["membership"]):
        agg = db.execute("SELECT author,count(*) AS n FROM history WHERE membership=? GROUP BY author",
                         [context]).fetchnumpy()
        counts = np.zeros(len(support),dtype=np.int64)
        counts[np.searchsorted(support_ids,agg["author"])] = agg["n"]
        context_counts[context] = counts

    histories = {}
    history_rows = db.execute("""
        SELECT sharer,author,sum(pow(2,(action_second-?)/86400.0)) AS weight
        FROM history WHERE sharer IN (SELECT DISTINCT sharer FROM sample) GROUP BY ALL
        ORDER BY sharer,author
    """, [CUTOFF]).fetchnumpy()
    people, starts = np.unique(history_rows["sharer"],return_index=True)
    destinations = np.searchsorted(support_ids,history_rows["author"])
    for account,start,stop in zip(people,starts,[*starts[1:],len(destinations)]):
        histories[account] = (destinations[start:stop],history_rows["weight"][start:stop])

    settings = [(0,0,0),(1,0,0),(2,0,0),(4,0,0),(1,1,0),(2,1,0),(4,1,0)]
    combinations = [(t,s,l) for t,s,_ in settings for l in (0,1,2,4)]
    values = np.empty((len(sampled["author"]),len(combinations)))
    unseen = np.empty(len(values),dtype=bool)
    support_cov = controls[support].astype(np.float32)
    support_repertoire = repertoire[support]
    support_words = unigrams[support] if unigram_control else None
    sharers = np.searchsorted(accounts,sampled["sharer"])
    choices = np.searchsorted(support_ids,sampled["author"])
    for start in range(0,len(values),32):
        stop = min(start+32,len(values))
        writer = sharers[start:stop]
        topic = controls[writer,:9].astype(np.float32) @ support_cov[:,:9].T
        stance = controls[writer,9:].astype(np.float32) @ support_cov[:,9:].T
        language = repertoire[writer] @ support_repertoire.T
        words = unigrams[writer] @ support_words.T if unigram_control else None
        for i in range(start, stop):
            j = i-start
            sharer = sampled["sharer"][i]
            own = np.searchsorted(support_ids,sharer)
            if own==len(support) or support_ids[own]!=sharer:
                own = None
            dest, weight = histories.get(sharer,([],np.array([])))
            unseen[i] = choices[i] not in dest
            mass = history_mass(data["popularity"][support],
                                context_counts[sampled["membership"][i]],own,dest,
                                weight*np.exp2(-(sampled["action_second"][i]-CUTOFF)/86400),
                                data["label"][support]==sampled["label"][i])
            if unigram_control:
                mass *= np.exp(words[j])
            for col,(t,s,l) in enumerate(combinations):
                tilted = mass*np.exp(t*topic[j]+s*stance[j]+l*language[j])
                total = tilted.sum()
                assert np.isfinite(total) and total>0 and tilted[choices[i]]>0
                if i==0 or i==len(values)-1:
                    assert np.isclose(np.sum(tilted/total),1,rtol=0,atol=1e-12)
                values[i,col] = np.log(tilted[choices[i]]/total)
    test = sampled["test"]
    means = values[~test].mean(axis=0)
    base = max((i for i,key in enumerate(combinations) if key[2]==0),key=lambda i: means[i])
    extended = max((i for i,key in enumerate(combinations) if key[:2]==combinations[base][:2]),
                   key=lambda i:means[i])
    criterion = values[:,extended]-values[:,base]
    fixed = combinations.index((*combinations[base][:2],1))
    fixed_criterion = values[:,fixed]-values[:,base]

    def summary(mask, gains=criterion):
        if mask.sum()==0:
            return {"actions":0}
        y = gains[mask]
        groups, cluster = np.unique(sampled["sharer"][mask],return_inverse=True)
        average = y.mean()
        residuals = np.bincount(cluster,weights=y-average)
        se = (np.linalg.norm(residuals)/len(y)*np.sqrt(len(groups)/(len(groups)-1))
              if len(groups)>1 else None)
        return dict(actions=int(mask.sum()),sharers=len(groups),mean_gain=float(average),
                    clustered_se=float(se) if se is not None else None,
                    baseline=float(values[mask,base].mean()),network=float(values[mask,0].mean()))

    top = np.argsort(data["popularity"][support])[-max(1,len(support)//100):]
    train_target = db.execute("SELECT DISTINCT target FROM history WHERE target IN (SELECT target FROM sample)").fetchnumpy()["target"]
    return dict(
        fixed_coefficient_one_test_gain=float(fixed_criterion[test].mean()),
        fixed_coefficient_one={
            "test":summary(test,fixed_criterion),
            "seen":summary(test & ~unseen,fixed_criterion),
            "unseen":summary(test & unseen,fixed_criterion),
            "outside_top_percent":summary(test & ~np.isin(choices,top),fixed_criterion),
        },
        candidate_authors=len(support),baseline_settings=combinations[base],
        repertoire_settings=combinations[extended],calibration=summary(~test),test=summary(test),
        unseen=summary(test & unseen),seen=summary(test & ~unseen),
        outside_top_percent=summary(test & ~np.isin(choices,top)),
        new_originals=summary(test & ~np.isin(sampled["target"],train_target)),
        focal={str(g):summary(test & (sampled["label"]==g)) for g in (0,3)},
        controls=dict(candidate_topic_fraction=float((support_cov[:,3:9].sum(axis=1)>0).mean()),
                      candidate_explicit_stance_fraction=float((support_cov[:,9:].sum(axis=1)>0).mean()),
                      candidate_repertoire_fraction=float((support_repertoire.sum(axis=1)>0).mean())),
    )


def audit_stance(packet):
    """Compare explicit hashtag hits to each reader's own-criticism labels."""
    outcome = {}
    for reader in ("A","B"):
        counts = np.zeros((2,4),dtype=int)
        files = sorted((packet/"submissions").glob(f"independente_lote_*_voluntario_{reader}.tsv"))
        if len(files)!=6:
            raise ValueError("Expected six original authored annotation batches per reader")
        for path in files:
            with path.open(encoding="utf-8-sig",newline="") as f:
                for row in csv.DictReader(f,delimiter="\t"):
                    for i,(candidate,pattern) in enumerate(zip(("lula","bolsonaro"),STANCE)):
                        label = row[f"{candidate}_rotulo"].strip()
                        if label=="Indeterminado":
                            continue
                        hit = bool(re.search(pattern,row["texto_focal"].lower()))
                        positive = label=="Crítica própria"
                        counts[i,int(hit)*2+int(positive)] += 1
        outcome[reader] = dict(zip(("lula","bolsonaro"),counts.tolist()))
    return outcome


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("corpus","evidence","train","dev","accounts","labels","output"):
        parser.add_argument(name,type=Path)
    parser.add_argument("--size",type=int,default=1024)
    parser.add_argument("--representation",choices=("template","bigram"),default="template")
    parser.add_argument("--unigram-control",action="store_true")
    parser.add_argument("--authored-annotations",type=Path)
    parser.add_argument("--threads",type=int,default=4)
    args = parser.parse_args()
    verify()
    began = perf_counter()
    with duckdb.connect(config={"threads":args.threads,"memory_limit":"8GB",
                                "temp_directory":str(args.output.parent/"spill")}) as db:
        coverage,cohort = prepare(db,args.corpus,args.evidence,args.train,args.dev,
                                  args.accounts,args.labels,args.size,args.representation,args.unigram_control)
        prepared = perf_counter()
        report = score(db,args.unigram_control)
    if args.authored_annotations:
        report["stance_audit"] = audit_stance(args.authored_annotations)
    report.update(representation=args.representation,unigram_control=args.unigram_control,coverage=coverage,cohort_by_day_query=cohort,sample_per_split=args.size,
                  preparation_seconds=prepared-began,score_seconds=perf_counter()-prepared,
                  threads=args.threads,versions={"duckdb":duckdb.__version__,"numpy":np.__version__},
                  input_sha256={k:digest(getattr(args,k)) for k in ("evidence","train","dev","accounts","labels")})
    atomic_json(args.output,report)


if __name__=="__main__":
    main()
