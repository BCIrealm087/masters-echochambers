"""Run the M3 sensitivity addendum without changing the frozen evaluator."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import fcntl
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter
import traceback

import numpy as np

from m3_holdout import REPORTS, verify_evaluation, verify_frozen
from m3_reference_precision import importance_report
from m3_reference_score import HOLDOUT_DAYS, atomic_json, digest, load_strata, pack

PLAN = REPORTS / "m3-sensitivity-addendum.json"


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def seed(*parts):
    return int.from_bytes(sha256(":".join(map(str, parts)).encode()).digest()[:8], "little")


def load(path):
    return json.loads(path.read_text())


def check(path, fingerprint):
    if digest(path) != fingerprint:
        raise ValueError(f"Fingerprint mismatch: {path}")


def reverse_payload(data):
    action, original = data["action_second"], data["original_second"]
    edge = max(action.max(), original.max())
    rows = np.argsort(edge-original, kind="stable")
    return pack(data["author"][rows], (edge-original)[rows], data["sharer"], edge-action,
                data["author_group"][rows], data["sharer_group"])


def pilot_check(seconds, draws, count, workers, plan):
    estimate = seconds * count / draws
    if estimate > plan["exact_stage_estimated_limit_seconds"]:
        raise RuntimeError(f"Pilot projects {estimate/60:.1f} minutes with {workers} workers")
    return estimate


def analyze(observed, shares, primary, plan):
    mean = float(shares.mean())
    mcse = float(shares.std(ddof=1) * 100 / np.sqrt(len(shares)))
    half = 1.96 * mcse
    excess = 100*(observed-mean)
    targets = [5, primary-5]
    near = any(abs(excess-threshold) <= plan["threshold_guard_band_pp"] for threshold in targets)
    precise = half <= plan["max_mean_mc_half_width_pp"]
    return dict(draws=len(shares), observed_share=observed, reference_mean_share=mean,
                excess_pp=excess, difference_from_primary_pp=excess-primary,
                reference_central_95_share=np.quantile(shares, [.025, .975]).tolist(),
                reference_mean_mcse_pp=mcse, excess_mc_95_pp=[excess-half, excess+half],
                extend=not precise or near, draw_precision_met=precise,
                near_comparison_threshold=near)


def exact_batch(binary, payload, name, count, case_seed, timeout, cap, slots, path):
    if path.exists():
        data = load(path)
    else:
        began = perf_counter()
        result = subprocess.run(
            [str(binary), str(count), str(case_seed), str(cap*count)],
            input=payload, capture_output=True, timeout=timeout,
        )
        if result.returncode:
            raise RuntimeError(f"{name} exited {result.returncode}: {result.stderr.decode().strip()}")
        proposals, visited = map(int, result.stderr.split())
        data = dict(seed=case_seed, scores=list(map(int, result.stdout.split())),
                    proposals=proposals, visited=visited, seconds=perf_counter()-began)
        if len(data["scores"]) == count:
            atomic_json(path, data)
    if (data["seed"] != case_seed or len(data["scores"]) != count or
            not all(0 <= x <= slots for x in data["scores"])):
        raise ValueError(f"Invalid batch checkpoint: {path}")
    return data


def exact(args, plan, freeze, case, path):
    name = case["name"]
    ledger = args.work / "holdout.parquet"
    accounts, membership = args.accounts, args.membership
    if "scenario" in case:
        variant = freeze["endpoint_scenarios"][case["scenario"]]
        path_refit = args.refits / case["scenario"]
        ledger = args.work / "endpoint-completions" / f"{case['scenario']}.parquet"
        accounts, membership = path_refit / "accounts.npy", path_refit / variant["partition_file"]
        for item, key in ((ledger, "holdout_ledger_sha256"), (accounts, "accounts_sha256"),
                          (membership, "partition_sha256")):
            check(item, variant[key])
    strata = []
    for day, context, data in load_strata(
            ledger, np.load(accounts), np.load(membership), days=HOLDOUT_DAYS,
            exclude=tuple(case["exclude"]) if "exclude" in case else None):
        internal = np.count_nonzero(data["sharer_group"] == data["author_group"])
        strata.append((day, context, len(data["sharer"]), int(internal), reverse_payload(data)))
    if not strata:
        raise ValueError("No eligible actions")
    workers = plan["reference_workers_per_case"]
    slots = sum(x[2] for x in strata)
    observed = sum(x[3] for x in strata)/slots
    clock = perf_counter()

    def chunks(phase, start, end, timeout):
        pending = []
        with ThreadPoolExecutor(max_workers=workers) as pool:
            for offset in range(start, end, plan["exact_batch_size"]):
                count = min(plan["exact_batch_size"], end-offset)
                for index, (_, _, size, _, payload) in enumerate(strata):
                    key = seed(plan["seed"], name, phase, index, offset)
                    dest = path / f"{phase}-{index:02}-{offset:04}.json"
                    pending.append((index, pool.submit(exact_batch, args.native, payload, name,
                                    count, key, timeout, plan["proposals_per_draw"], size, dest)))
            rows = [[] for _ in strata]
            try:
                for index, future in pending:
                    rows[index].append(future.result())
            except Exception:
                for _, future in pending:
                    future.cancel()
                raise
        return rows

    first = plan["pilot_draws"]
    pilot = chunks("pilot", 0, first, plan["pilot_batch_timeout_seconds"])
    estimate = pilot_check(sum(r["seconds"] for row in pilot for r in row)/workers,
                           first, plan["initial_exact_draws"], workers, plan)
    atomic_json(path / "pilot-summary.json", dict(
        estimated_initial_seconds=estimate, workers=workers, pilot_draws=first,
        per_stratum=[dict(day=st[0], context=st[1], slots=st[2],
                          proposals=sum(r["proposals"] for r in row),
                          worker_seconds=sum(r["seconds"] for r in row))
                     for st, row in zip(strata, pilot)]))
    saved = [[] for _ in strata]
    start = 0
    for end in (plan["initial_exact_draws"], plan["max_exact_draws"]):
        if start and estimate * end / plan["initial_exact_draws"] > plan["exact_stage_estimated_limit_seconds"]:
            result["extension_disposition"] = "estimated time budget exceeded"
            break
        rows = chunks("draw", start, end, plan["production_batch_timeout_seconds"])
        for old, new in zip(saved, rows):
            old.extend(new)
        combined = sum(np.concatenate([r["scores"] for r in rs]) for rs in saved)
        result = analyze(observed, combined/slots, plan["primary_excess_pp"], plan)
        atomic_json(path / "latest-estimate.json", result)
        if not result["extend"]:
            break
        start = end
    return dict(result, method="exact compact reverse, event weighted", slots=slots,
                elapsed_seconds=perf_counter()-clock, observed_internal=sum(x[3] for x in strata),
                strata=[dict(day=d, context=c, slots=n, proposals=sum(r["proposals"] for r in rs))
                        for (d,c,n,_,_), rs in zip(strata, saved)])


def dyad(args, plan, case, path):
    clock = perf_counter()
    result = None
    for count in (plan["pilot_draws"], plan["initial_exact_draws"], plan["max_exact_draws"]):
        if result is not None and estimate*count/plan["initial_exact_draws"] > plan["exact_stage_estimated_limit_seconds"]:
            result["extension_disposition"] = "estimated time budget exceeded"
            break
        pilot = count == plan["pilot_draws"]
        directory = path/("pilot-batches" if pilot else "batches")
        draw_seed = seed(plan["seed"], "distinct-dyads", "pilot" if pilot else "draw")
        started = perf_counter()
        # The frozen command defaults to discovery dates. Invoke its public API
        # with explicit holdout dates in a fresh process so its wall time is bounded.
        command = [sys.executable, "-c",
                   "from m3_run_revised_sensitivities import dyad_child; dyad_child()",
                   str(args.work/"holdout.parquet"), str(args.accounts), str(args.membership),
                   str(args.baseline), str(directory), "--draws", str(count),
                   "--workers", str(plan["dyad_workers"]), "--seed", str(draw_seed)]
        run = subprocess.run(command, capture_output=True, timeout=plan["exact_stage_estimated_limit_seconds"])
        if run.returncode:
            raise RuntimeError(run.stderr.decode().strip())
        raw = json.loads(run.stdout)
        if count == plan["pilot_draws"]:
            seconds = perf_counter()-started
            estimate = pilot_check(seconds, count, plan["initial_exact_draws"],
                                   plan["dyad_workers"], plan)
            atomic_json(path/"pilot-summary.json", dict(draws=count, seconds=seconds,
                        proposed_initial_seconds=estimate, workers=plan["dyad_workers"]))
            continue
        pairs = [load(path/"batches"/f"draw-{i:05d}.json") for i in range(count)]
        shares = np.array([inside/total for total, inside in pairs])
        result = analyze(raw["observed_share"], shares, plan["primary_excess_pp"], plan)
        result["observed_distinct_dyads"] = raw["observed_distinct_dyads"]
        atomic_json(path/"latest-estimate.json", result)
        if not result["extend"]:
            break
    return dict(result, method="exact whole-window distinct dyads", elapsed_seconds=perf_counter()-clock)


def dyad_child():
    from m3_distinct_dyads import score
    parser = argparse.ArgumentParser()
    for name in ("ledger", "accounts", "membership", "binary", "output"):
        parser.add_argument(name, type=Path)
    for name in ("draws", "workers", "seed"):
        parser.add_argument(f"--{name}", type=int, required=True)
    a = parser.parse_args()
    print(json.dumps(score(a.binary, a.ledger, a.accounts, a.membership, a.output,
                          draws=a.draws, workers=a.workers, seed=a.seed, days=HOLDOUT_DAYS)))


def pooled(args, plan, case, path):
    clock = perf_counter()
    payload = path/"forward.bin"
    if not payload.exists():
        from m3_reference_score import SCORE_COLUMNS
        data = next(load_strata(args.work/"holdout.parquet", np.load(args.accounts),
                               np.load(args.membership), days=HOLDOUT_DAYS, stratify="pooled"))[2]
        temp = payload.with_suffix(".tmp")
        temp.write_bytes(pack(*(data[column] for column in SCORE_COLUMNS)))
        temp.replace(payload)
    observed = plan["primary_observed_share"]
    result = None
    for count in (plan["pooled_pilot_draws"], plan["pooled_initial_draws"],
                  plan["pooled_max_draws"]):
        trials = []
        for replicate in range(1 if count == plan["pooled_pilot_draws"] else 2):
            record = path/f"weighted-{count}-{replicate}.json"
            if not record.exists():
                trial = importance_report(args.weighted, payload, count,
                    seed(plan["seed"], case["name"], count, replicate), timeout=plan["pooled_timeout_seconds"])
                atomic_json(record, trial)
            trials.append(load(record))
        if count == plan["pooled_pilot_draws"]:
            atomic_json(path/"pilot-summary.json", dict(draws=count, seconds=trials[0]["seconds"],
                        proposals=trials[0]["proposals"], ess=trials[0]["ess"]))
            pilot_check(trials[0]["seconds"], count, plan["pooled_initial_draws"], 1,
                        dict(exact_stage_estimated_limit_seconds=plan["pooled_timeout_seconds"]))
            continue
        a, b = trials
        agree_mean = abs(a["mean_pp"]-b["mean_pp"])
        agree_range = max(abs(p-q) for p,q in zip(a["reference_quantiles_pp"],
                                                  b["reference_quantiles_pp"]))
        center = (a["mean_pp"]+b["mean_pp"])/2
        mcse = float(np.hypot(a["mean_mcse_pp"], b["mean_mcse_pp"])/2)
        qualified = (agree_mean <= plan["pooled_mean_agreement_pp"] and
                     agree_range <= plan["pooled_endpoint_agreement_pp"] and
                     all(t["ess"]/count >= plan["pooled_minimum_ess_fraction"] for t in trials))
        result = dict(method="pooled sequential importance sampling", draws_per_repeat=count,
                      repeats=trials, mean_difference_pp=agree_mean,
                      max_endpoint_difference_pp=agree_range, qualified=qualified,
                      observed_share=observed, reference_mean_pp=center, reference_mean_mcse_pp=mcse,
                      excess_pp=100*observed-center,
                      p_value_disposition="not part of this addendum",
                      elapsed_seconds=perf_counter()-clock)
        if qualified:
            break
    return result


def execute(args, plan, freeze, case):
    path = args.output / case["name"]
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    status = path/"status.json"
    fingerprint = digest(PLAN)
    saved = load(status) if status.exists() else {}
    if saved.get("state") == "complete" and saved.get("addendum_sha256") == fingerprint:
        check(path/"result.json", saved["result_sha256"])
        return case["name"], "complete"
    started = now()
    state = "failed"
    atomic_json(status, dict(state="running", started_utc=started, addendum_sha256=fingerprint))
    try:
        function = case["method"]
        if function == "exact":
            result = exact(args, plan, freeze, case, path)
        elif function == "dyad":
            result = dyad(args, plan, case, path)
        else:
            result = pooled(args, plan, case, path)
        atomic_json(path/"result.json", result)
        state = "complete"
        details = dict(result_sha256=digest(path/"result.json"))
    except Exception as error:
        (path/"failure.log").write_text(traceback.format_exc())
        details = dict(error=str(error))
    atomic_json(status, dict(state=state, started_utc=started, finished_utc=now(),
                            addendum_sha256=fingerprint, **details))
    print(f"{now()} {case['name']} {state}", flush=True)
    return case["name"], state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("discovery", "accounts", "membership", "work",
                 "baseline", "native", "weighted", "refits", "output"):
        parser.add_argument(name, type=lambda value: Path(value).resolve())
    args = parser.parse_args()
    plan = load(PLAN)
    freeze = verify_evaluation(args.work, args.baseline)
    verify_frozen(args.discovery, args.accounts, args.membership)
    check(args.work/"holdout.parquet", freeze["holdout_ledger_sha256"])
    for name, binary in (("native", args.native), ("weighted", args.weighted)):
        check(binary, plan[name+"_binary_sha256"])
    check(Path(__file__), plan["workflow_sha256"])
    check(REPORTS/"m3-evaluation-freeze.json", plan["frozen_evaluator_sha256"])
    for filename, fingerprint in plan["support_sha256"].items():
        check(Path(__file__).with_name(filename), fingerprint)
    cases = plan["queue"]
    args.output.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (args.output/"lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX|fcntl.LOCK_NB)
        status = args.output/"workflow-status.json"
        atomic_json(status, dict(state="running", started_utc=now(),
                    cases=[c["name"] for c in cases], addendum_sha256=digest(PLAN)))
        with ThreadPoolExecutor(max_workers=4) as pool:
            jobs = [pool.submit(execute, args, plan, freeze, case) for case in cases]
            states = dict(job.result() for job in jobs)
        done = "complete" if all(x=="complete" for x in states.values()) else "completed_with_limits"
        atomic_json(status, dict(state=done, finished_utc=now(), jobs=states,
                                addendum_sha256=digest(PLAN)))
    print(f"{now()} {done}\a", flush=True)


if __name__ == "__main__":
    main()
