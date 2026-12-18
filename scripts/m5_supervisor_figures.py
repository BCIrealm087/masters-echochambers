"""Render the held-out repost, item circulation, and authored criticism figures."""
import argparse
import json
from pathlib import Path

import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
import numpy as np

from m4_item_overlap import verify_inputs

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "docs/reports"
INK = "#172432"
BLUE = "#28688F"
ORANGE = "#A74729"
GRAY = "#647586"
LIGHT = "#E4E8EB"


def read(name):
    return json.loads((REPORTS / name).read_text())


def save(fig, out, stem):
    for ext in ("png", "pdf"):
        fig.savefig(out / f"{stem}.{ext}", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def heading(fig, title, subtitle):
    fig.text(.07,.96,title,fontsize=18,weight="bold",va="top")
    fig.text(.07,.89,subtitle,fontsize=10,color=GRAY,va="top")


def bars(ax, labels, values, colors, labels_at_end, right, xlabel):
    y = np.arange(len(labels))
    ax.barh(y,values,color=colors,height=.52)
    for pos,value,label in zip(y,values,labels_at_end):
        ax.text(value+right*.024,pos,label,va="center",weight="bold",fontsize=11)
    ax.set(yticks=y,yticklabels=labels,xlim=(0,right),xlabel=xlabel)
    ax.invert_yaxis()
    ax.grid(axis="x",color=LIGHT)
    ax.set_axisbelow(True)


def repost(out):
    primary = read("m3-holdout-second-review.json")["primary"]
    values = [100*primary[key] for key in ("observed_share","expected_share")]
    fig,ax = plt.subplots(figsize=(8.4,3.6))
    fig.subplots_adjust(left=.28,right=.96,top=.73,bottom=.26)
    heading(fig,"Reposts stayed within the frozen groups",
            "Held-out native reposts · 19–21 October 2022 · São Paulo time")
    bars(ax,["Observed","Day-and-query reference"],values,[BLUE,GRAY],
         [f"{x:.2f}%" for x in values],112,"Share of eligible reposts within the same group (%)")
    ax.set_xticks(range(0,101,20))
    fig.text(.07,.06,f"{primary['slots']:,} eligible reposts · Excess of {primary['excess_percentage_points']:.2f} percentage points",
             color=GRAY,fontsize=9)
    save(fig,out,"01-internal-reposting")


def overlap(out):
    data = read("m4-item-overlap-holdout-observed.json")
    ref = read("m4-item-overlap-holdout-date-query.json")["review"]["metrics"]["shared"]["mean"]
    values = [data["overlap"],ref]
    shares = [100*data["overlap"]/data["union"],
              100*data["binary_edges_to_shared_items"]/data["binary_edges"]]
    fig,axes = plt.subplots(1,2,figsize=(12.5,3.9))
    fig.subplots_adjust(left=.17,right=.97,top=.69,bottom=.24,wspace=.76)
    heading(fig,"Few shared originals carried most of the repost links",
            "Groups 0 and 3 · 19–21 October 2022 · São Paulo time")
    bars(axes[0],["Observed","Date-and-query\nreference mean"],values,[BLUE,GRAY],
         [f"{x:,.0f}" for x in values],75000,"Shared distinct originals")
    bars(axes[1],["Distinct originals\nin the combined repertoire","Account–post links\nacross assigned sharers"],
         shares,[BLUE,ORANGE],[f"{x:.2f}%" for x in shares],100,"Share associated with the shared originals (%)")
    fig.text(.07,.04,"An account–post link counts a distinct sharer–original pair.",fontsize=9,color=GRAY)
    save(fig,out,"02-shared-originals")


def criticism(out):
    data = read("m5-authored-main-final.json")["estimates"]["primary"]
    fig,ax = plt.subplots(figsize=(9.6,4.3))
    fig.subplots_adjust(left=.25,right=.96,bottom=.28,top=.73)
    heading(fig,"Candidate criticism differed between the groups",
            "600 writers · One sampled qualifying post per writer · 19–21 October 2022")
    series = ("joint_lula","A_bolsonaro","B_bolsonaro")
    for y,key in enumerate(series):
        result = data[key]
        point = 100*result["contrast"]["determinate"]
        low,high = [100*v for v in result["bootstrap_97_5"]["determinate"]]
        color = BLUE if key=="joint_lula" else ORANGE
        ax.errorbar(point,y,xerr=[[point-low],[high-point]],fmt="o",color=color,capsize=4,lw=2.2)
        ax.text(high+1.4,y,f"{point:+.1f} pp",va="center",color=color,weight="bold")
    ax.axvline(0,color=GRAY,lw=1)
    ax.set(yticks=range(3),yticklabels=["Lula · Joint review","Bolsonaro · Reader A","Bolsonaro · Reader B"],
           xlim=(-46,49),ylim=(2.55,-.55),xlabel="Group 0 minus group 3 · Percentage-point difference")
    ax.grid(axis="x",color=LIGHT)
    ax.set_axisbelow(True)
    fig.text(.07,.10,"Determinate posts only · 97.5% bootstrap intervals",fontsize=9,color=GRAY)
    fig.text(.07,.045,"Bolsonaro estimates are reader-specific. Positive agreement was 75.7%, below the 80% gate.",
             fontsize=9,color=GRAY)
    save(fig,out,"03-authored-criticism")


def aggregate(ledger, accounts, groups):
    freeze = verify_inputs(ledger,accounts,groups,True)
    with duckdb.connect(config={"threads":4}) as db:
        db.register("membership",{"account":np.load(accounts),"gid":np.load(groups)})
        edges = db.execute("""
            SELECT s.gid AS src,a.gid AS dst,count(*) AS n
            FROM read_parquet(?) h JOIN membership s ON s.account=h.sharer
            LEFT JOIN membership a ON a.account=h.author
            WHERE h.author<>h.sharer AND h.membership<>'unknown'
            GROUP BY ALL
        """,[str(ledger)]).fetchall()
    observed = sum(n for _,_,n in edges)
    internal = sum(n for src,dst,n in edges if src==dst)
    if (observed!=sum(r["eligible"] for r in freeze["primary_margins"])
            or internal/observed!=read("m3-holdout-second-review.json")["primary"]["observed_share"]):
        raise ValueError("Graph totals differ from the published holdout")
    counts = {}
    for src,_,n in edges:
        counts[src] = counts.get(src,0)+n
    named = sorted(counts,key=lambda g:(-counts[g],g))[:3]
    nodes = [str(n) for n in named]+["Other groups","Outside partition"]
    idx = {node:i for i,node in enumerate(nodes)}
    matrix = np.zeros((len(nodes),len(nodes)),dtype=np.int64)
    for src,dst,n in edges:
        left = str(src) if src in named else "Other groups"
        right = "Outside partition" if dst is None else str(dst) if dst in named else "Other groups"
        matrix[idx[left],idx[right]]+=n
    return dict(nodes=nodes, matrix=matrix.tolist(), eligible_actions=observed, internal_actions=internal,
                top_outgoing_groups=[{"group":int(g),"actions":counts[g]} for g in
                                     sorted(counts,key=lambda g:(-counts[g],g))[:8]],
                groups_with_outgoing=len(counts), frozen_groups=len(set(np.load(groups).tolist())),
                holdout_ledger_sha256=freeze["holdout_ledger_sha256"])


def graph(out,data):
    matrix = np.array(data["matrix"])
    nodes = data["nodes"]
    colors = [BLUE,ORANGE,GRAY,GRAY,GRAY]
    positions = [(0,1.0),(2.8,1.0),(1.4,2.15),(-.03,-.14),(2.86,-.14)]
    fig,(ax,hm) = plt.subplots(1,2,figsize=(13,5.5),gridspec_kw={"width_ratios":[1,1.1]})
    fig.subplots_adjust(left=.05,right=.98,top=.76,bottom=.32,wspace=.30)
    heading(fig,"Where the frozen groups directed their reposts",
            "19–21 October 2022 · Arrows run from the sharer's group to the original author's group")
    ax.set(xlim=(-.55,3.39),ylim=(-.84,2.58)); ax.axis("off")
    ax.set_title("Between-node flows of 1,000 reposts or more",fontsize=10)
    for i,start in enumerate(positions):
        for j,end in enumerate(positions):
            n = matrix[i,j]
            if i==j or n<1000:
                continue
            arrow = FancyArrowPatch(start,end,connectionstyle="arc3,rad=0.16",
                arrowstyle="-|>", mutation_scale=13, shrinkA=20, shrinkB=23,
                linewidth=.75+1.2*np.log10(n/1000),color=colors[i],alpha=.72)
            ax.add_patch(arrow)
    for i,(x,y) in enumerate(positions):
        ax.scatter(x,y,s=1050 if i<2 else 790,color=colors[i],zorder=3,edgecolors="white",linewidths=1.5)
        if i<3:
            ax.text(x,y,f"Group\n{nodes[i]}",color="white",ha="center",va="center",
                    fontsize=8.5,weight="bold",zorder=4)
        else:
            ax.text(x,y-.38,nodes[i],color=INK,ha="center",va="top",
                    fontsize=8.5,weight="bold",zorder=4)
    names = [f"Group {n}" if n.isdigit() else n for n in nodes]
    hm.imshow(np.log10(matrix+1),cmap="Blues",aspect="auto",vmin=0,vmax=np.log10(matrix.max()+1))
    hm.set(xticks=range(5),xticklabels=names,yticks=range(5),yticklabels=names,
           xlabel="Original author's group",ylabel="Sharer's group")
    hm.tick_params(axis="x",rotation=25)
    hm.set_title("All eligible repost counts",fontsize=10)
    for (i,j),n in np.ndenumerate(matrix):
        hm.text(j,i,f"{n:,}" if i<4 else "—",ha="center",va="center",fontsize=8.5,
                color="white" if n>=35000 else INK)
    fig.text(.07,.065,f"Groups 0 and 3 are the focal groups. Group 1 is the next most active by repost count. "
                      f"Other groups pools the remaining {data['frozen_groups']-3:,} detected groups.",
             fontsize=9,color=GRAY)
    fig.text(.07,.025,"The matrix includes within-node flows. The pooled diagonal also includes flows between smaller groups. "
                      "Color uses a logarithmic scale.",fontsize=9,color=GRAY)
    save(fig,out,"04-directed-group-reposts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("ledger","accounts","groups","output"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    plt.rcParams.update({"font.family":"DejaVu Sans","text.color":INK,"axes.labelcolor":INK,
                         "xtick.color":INK,"ytick.color":INK,"axes.spines.top":False,
                         "axes.spines.right":False})
    args.output.mkdir(parents=True,exist_ok=True)
    data = aggregate(args.ledger,args.accounts,args.groups)
    (args.output/"directed-group-reposts.json").write_text(json.dumps(data,indent=2)+"\n")
    repost(args.output)
    overlap(args.output)
    criticism(args.output)
    graph(args.output,data)
