"""Estimate the frozen authored contrasts after verifying joint Lula adjudication."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import random

from m5_score_annotation import LABELS, SOURCES, read

CRITICISM, UNKNOWN = LABELS[2:]
CANDIDATES = ("lula", "bolsonaro")


def load(packet):
    original = {}
    readers = [{}, {}]
    for batch in range(1, 7):
        stem = f"independente_lote_{batch:02}"
        header, baseline = read(packet / f"{stem}.tsv")
        if len(baseline) != 100 or original.keys() & baseline.keys():
            raise ValueError("Invalid baseline batch")
        original.update(baseline)
        for name, combined in zip(("A", "B"), readers):
            fields, ratings = read(packet / "submissions" / f"{stem}_voluntario_{name}.tsv")
            if fields != header or ratings.keys() != baseline.keys():
                raise ValueError("Reader batch schema or membership mismatch")
            for key, row in ratings.items():
                if any(row[f] != baseline[key][f] for f in SOURCES):
                    raise ValueError("Reader source mismatch")
                if any(row[c+"_rotulo"].strip() not in LABELS for c in CANDIDATES):
                    raise ValueError("Invalid independent label")
            combined.update(ratings)

    _, reference = read(packet/"adjudication/adjudicacao_lula.tsv")
    submissions = packet/"adjudication/submissions"
    _, decisions = read(submissions/"adjudicacao_lula_consenso_A_B.tsv")
    _, trace = read(submissions/"adjudicacao_lula_rastreabilidade_A_B.tsv")
    different = {key for key in original
                 if readers[0][key]["lula_rotulo"].strip()!=readers[1][key]["lula_rotulo"].strip()}
    if set(reference)!=different or decisions.keys()!=reference.keys() or trace.keys()!=reference.keys():
        raise ValueError("Unexpected Lula adjudication membership")
    recorded = {}
    outcome_fields = {"decisao_conjunta","justificativa","confirmacao_A","confirmacao_B"}
    for key, row in decisions.items():
        if set(row)!=set(reference[key]) or any(
            row[field]!=value for field,value in reference[key].items() if field not in outcome_fields
        ):
            raise ValueError("Decision altered reference fields")
        if any(trace[key][field]!=row[field] for field in (*SOURCES,"candidato","lote",
                "decisao_conjunta","confirmacao_A","confirmacao_B")):
            raise ValueError("Traceability sheet does not match decision")
        if (trace[key]["A_rotulo_original"] != row["A_rotulo"] or
                trace[key]["B_rotulo_original"] != row["B_rotulo"]):
            raise ValueError("Traceability sheet altered original labels")
        if all(row[field].strip().lower()=="sim" for field in ("confirmacao_A","confirmacao_B")):
            if row["decisao_conjunta"] not in LABELS or not row["justificativa"].strip():
                raise ValueError("Invalid confirmed decision")
            recorded[key] = row["decisao_conjunta"]

    manifest = json.loads((packet/"manifest.json").read_text())
    design = json.loads((packet/"crosswalk.json").read_text())["items"]
    if ({r["packet_key"] for r in design}!=set(original) or len(design)!=600 or
            len({r["sharer"] for r in design})!=600 or
            Counter(r["actor_group"] for r in design)!={"0":300,"3":300}):
        raise ValueError("Crosswalk differs from the frozen design")
    for row in design:
        key = row["packet_key"]
        for name, reader in zip(("A","B"),readers):
            for candidate in CANDIDATES:
                row[name+"_"+candidate] = reader[key][candidate+"_rotulo"].strip()
        row["joint_lula"] = (recorded.get(key,UNKNOWN) if key in different else row["A_lula"])
    return design, manifest["writer_frame"], different, recorded


def contribution(row, outcome, restriction):
    weight = 1.0
    if restriction:
        if not row[restriction]:
            return (0.0,0.0,0.0,0.0)
        denominator = {"context_ok":"context_posts","duplicate_free":"duplicate_free_posts"}[restriction]
        weight = row["posts"]/row[denominator]
    return (weight, weight*(row[outcome]==CRITICISM), weight*(row[outcome]==UNKNOWN), weight*weight)


def describe(total):
    weight, positive, unknown, squared = total
    return dict(determinate=positive/(weight-unknown), lower=positive/weight,
                upper=(positive+unknown)/weight, unknown=unknown/weight,
                weight_sum=weight,effective_n=weight*weight/squared)


def contrast(group0,group3):
    return (group0["determinate"]-group3["determinate"],
            group0["lower"]-group3["upper"],group0["upper"]-group3["lower"])


def intervals(values, coverage):
    values = sorted(values)
    def quantile(p):
        index = p*(len(values)-1)
        low = int(index)
        return values[low]+(index-low)*(values[min(low+1,len(values)-1)]-values[low])
    tail = (1-coverage)/2
    return [quantile(tail),quantile(1-tail)]


def estimate(design):
    outcomes = ("joint_lula","A_lula","B_lula","A_bolsonaro","B_bolsonaro")
    specs = [(name, outcome, restriction) for name,restriction in
             (("primary",None),("context","context_ok"),("duplicate_free","duplicate_free"))
             for outcome in outcomes]
    groups = [[r for r in design if r["actor_group"]==group] for group in ("0","3")]
    arrays = [[[contribution(r,outcome,restriction) for r in group] for group in groups]
              for _,outcome,restriction in specs]
    keys = ("determinate","lower","upper")
    results = {}
    for (frame,outcome,_),entries in zip(specs,arrays):
        g = [describe(list(map(sum,zip(*entry)))) for entry in entries]
        counts = [sum(row[0]>0 for row in entry) for entry in entries]
        weights = [[r[0] for r in entry if r[0]>0] for entry in entries]
        results.setdefault(frame,{})[outcome] = dict(
            groups=dict(zip(("0","3"),g)), contrast=dict(zip(keys,contrast(*g))),
            sample_sizes=counts,weight_range=[[min(w),max(w)] for w in weights])

    rng = random.Random(20261204)
    bootstrap = [[[] for _ in keys] for _ in specs]
    for _ in range(10_000):
        draws = [rng.choices(range(len(group)),k=len(group)) for group in groups]
        for entry, dest in zip(arrays,bootstrap):
            summaries = [describe(list(map(sum,zip(*(rows[i] for i in ii)))))
                         for rows,ii in zip(entry,draws)]
            for series,value in zip(dest,contrast(*summaries)):
                series.append(value)
    for (frame,outcome,_),values in zip(specs,bootstrap):
        results[frame][outcome]["bootstrap_97_5"] = {
            key:intervals(series,.975) for key,series in zip(keys,values)}

    clusters = defaultdict(list)
    for index,group in enumerate(groups):
        for row in group:
            clusters[row["body_digest"]].append((index, row))
    blocks = []
    for members in clusters.values():
        block = []
        for outcome in outcomes:
            totals = [[0.0]*4,[0.0]*4]
            for index, row in members:
                for col,value in enumerate(contribution(row,outcome,None)):
                    totals[index][col] += value
            block.append(totals)
        blocks.append(block)
    values = {outcome: [[] for _ in keys] for outcome in outcomes}
    rng = random.Random(20261204)
    for _ in range(10_000):
        draw = rng.choices(blocks,k=len(blocks))
        for j,outcome in enumerate(outcomes):
            summaries = [describe(list(map(sum,zip(*(b[j][i] for b in draw))))) for i in (0,1)]
            for series,value in zip(values[outcome],contrast(*summaries)):
                series.append(value)
    return results,dict(repeated_clusters=sum(len(c)>1 for c in clusters.values()),
        maximum_cluster=max(map(len,clusters.values())),
        bootstrap_97_5={outcome:{key:intervals(series,.975)
                               for key,series in zip(keys,draws)}
                         for outcome,draws in values.items()})



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    design, frame, different, recorded = load(args.packet)
    estimates, clusters = estimate(design)
    channels = {}
    for channel in ("tweeted","replied_to","quoted"):
        group0, group3 = ([
            row for row in design if row["action_type"]==channel and row["actor_group"]==g
        ] for g in ("0","3"))
        channels[channel] = {
            outcome: {g:dict(Counter(r[outcome] for r in group))
                      for g,group in zip(("0","3"),(group0,group3))}
            for outcome in ("joint_lula","A_bolsonaro","B_bolsonaro")}
    targeted = {}
    for outcome in ("joint_lula","A_lula","B_lula","A_bolsonaro","B_bolsonaro"):
        targeted[outcome] = {}
        for g in ("0","3"):
            counts = Counter(row[outcome] for row in design if row["actor_group"]==g)
            denominator = counts[LABELS[1]] + counts[CRITICISM]
            targeted[outcome][g] = dict(criticism=counts[CRITICISM], targeted=denominator,
                                       rate=counts[CRITICISM]/denominator)
    result = dict(writer_frame=frame,targeted_descriptive=targeted, disagreements=len(different),
                  confirmed_decisions=dict(Counter(recorded.values())),
                  unconfirmed=len(different)-len(recorded), estimates=estimates,
                  body_cluster_sensitivity=clusters,channel_label_counts=channels)
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
