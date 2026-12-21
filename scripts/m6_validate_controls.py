"""Use existing M5 reader judgments to screen a candidate-criticism control."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
import sklearn

from m3_reference_score import atomic_json
from m5_estimate_authored_main import load
from m5_score_annotation import LABELS, SOURCES, read


def normalize(text):
    text = re.sub(r"https?://\S+|@[\w]+", " ", text.casefold())
    return " ".join(text.split())


def early(root):
    paths = (
        (root, "independente_voluntario_A.tsv", "revised_independente_voluntario_B_fixed.tsv"),
        (root/"recheck", "independente_nova_checagem_voluntario_A.tsv",
         "corrected_independente_nova_checagem_voluntario_B_corrigido.tsv"),
    )
    data = []
    for packet, name_a, name_b in paths:
        authored = json.loads((packet/"crosswalk.json").read_text())["authored"]
        header, baseline = read(packet/"independente.tsv")
        tables = [read(packet/"submissions"/name) for name in (name_a, name_b)]
        if any(fields != header or table.keys() != baseline.keys() for fields,table in tables):
            raise ValueError("Training packet identities differ")
        for item in authored:
            key = item["packet_key"]
            if not "2022-10-16" <= item["date"] <= "2022-10-18":
                raise ValueError("Unexpected training date")
            original = baseline[key]
            readers = [table[key] for _,table in tables]
            if any(row[field] != original[field] for row in readers for field in SOURCES):
                raise ValueError("Training packet text differs")
            ratings = {f"{who}_{candidate}": row[f"{candidate}_rotulo"].strip()
                       for who, row in zip("AB", readers) for candidate in ("lula", "bolsonaro")}
            if any(value not in LABELS for value in ratings.values()):
                raise ValueError("Invalid training label")
            data.append(dict(item, text=normalize(original["texto_focal"]),
                             context=normalize(original["texto_contexto"]), **ratings))
    return data


def later(root):
    packet = root/"authored-main"
    data, *_ = load(packet)
    baseline = {}
    for i in range(1,7):
        baseline.update(read(packet/f"independente_lote_{i:02}.tsv")[1])
    for row in data:
        if not "2022-10-19" <= row["date"] <= "2022-10-21":
            raise ValueError("Unexpected test date")
        original = baseline[row["packet_key"]]
        row["text"] = normalize(original["texto_focal"])
        row["context"] = normalize(original["texto_contexto"])
    return data


def metrics(truth, probability):
    pred = probability >= .5
    counts = Counter(zip(truth,pred))
    tp,fp = counts[True,True], counts[False,True]
    positives = sum(truth)
    return dict(n=len(truth), positives=int(positives), predicted_positive=int(tp+fp),
                average_precision=float(average_precision_score(truth,probability)),
                roc_auc=float(roc_auc_score(truth,probability)),
                brier=float(brier_score_loss(truth,probability)),
                precision=tp/(tp+fp) if tp+fp else None, recall=tp/positives)


def run(root):
    training = early(root)
    test = later(root)
    writers = {r["sharer"] for r in training}
    contents = {r[k] for r in training for k in ("text","context") if r[k]}
    clean = [r for r in test if r["sharer"] not in writers
             and all(r[k] not in contents for k in ("text","context"))]
    results = {}
    for candidate in ("lula","bolsonaro"):
        a,b = [f"{who}_{candidate}" for who in "AB"]
        counts = Counter(r["text"] for r in training)
        agreed = [r for r in training if r[a]==r[b] and r[a] in LABELS[:3]
                  and counts[r["text"]]==1 and r["text"]]
        model = make_pipeline(TfidfVectorizer(analyzer="char",ngram_range=(3,5),min_df=2,
                                               sublinear_tf=True,max_features=12000),
                              LogisticRegression(C=1,class_weight="balanced",max_iter=500))
        outcomes = [r[a]==LABELS[2] for r in agreed]
        model.fit([r["text"] for r in agreed],outcomes)
        result = dict(train=len(agreed),train_positive=sum(outcomes))
        for reader,col in zip("AB",(a,b)):
            result[reader] = {}
            for name,labels in (("all_determinate",LABELS[:3]),("target_present",LABELS[1:3])):
                items = [r for r in clean if r[col] in labels]
                truth = [r[col]==LABELS[2] for r in items]
                probabilities = model.predict_proba([r["text"] for r in items])[:,1]
                result[reader][name] = metrics(truth,probabilities)
        results[candidate] = result
    return dict(training_items=len(training),later_items=len(test),later_after_exclusions=len(clean),
                sklearn=sklearn.__version__,results=results)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("annotations",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    atomic_json(args.output,run(args.annotations))
