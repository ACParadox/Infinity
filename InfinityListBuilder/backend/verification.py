"""Permanent full local verification harness and M7 acceptance evidence.

The Windows entry point pulls main, then runs this module. All reports are
generated from the current run, including failures. No external official ITS
or competitive effectiveness claim follows from a successful local run.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from time import perf_counter
from uuid import uuid4
from xml.etree import ElementTree

PROJECT = Path(__file__).resolve().parents[1]
MILESTONES = {
    "M7A": "test_combat",
    "M7B": "test_order_economy",
    "M7C": "test_fireteam_tactics",
    "M7D": "test_deployment_plan",
    "M7E": "test_opponent",
    "M7F": "test_learning",
    "Integration": "test_m7_acceptance",
}
LIMITS = [
    "Local supported-rule acceptance only; official Army I.T.S. checks remain external.",
    "Provisional roster coverage warnings remain; no faction is promoted by this run.",
    "Combat, Orders, Fireteams, mission planning and opponent scores are heuristic models, not match predictions.",
    "Collection seed failures are reported separately; bounded search failure does not prove infeasibility.",
    "Real playtest effectiveness remains unverified; synthetic evidence tests only the learning contract.",
]


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def git(*args):
    return subprocess.check_output(["git",*args],cwd=PROJECT,text=True,encoding="utf-8",errors="replace").strip()


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def need(condition,message):
    if not condition:
        raise ValueError(message)


def junit_summary(path):
    tree=ElementTree.parse(path)
    rows=[]
    for case in tree.iter("testcase"):
        state="failed" if case.find("failure") is not None or case.find("error") is not None else (
            "skipped" if case.find("skipped") is not None else "passed")
        rows.append({"name":case.get("name",""),"class":case.get("classname",""),"status":state})
    return rows


def milestone_results(rows):
    results={}
    for name,module in MILESTONES.items():
        selected=[r for r in rows if r["class"].split(".")[-1]==module]
        counts={s:sum(r["status"]==s for r in selected) for s in ("passed","failed","skipped")}
        results[name]={**counts,"status":"passed" if counts["passed"] and not counts["failed"] and not counts["skipped"] else "failed"}
    return results


def verify_benchmark(document, snapshot, reference_ids):
    meta=document["metadata"]
    ids=set(snapshot["armies"])
    ids={int(k) for k in ids}
    need(len(ids)==45 and set(meta["armies"])==ids,"Benchmark must include all 45 registered armies.")
    need(meta["snapshot"]==snapshot["revision"] and meta["profile"]=="full","Benchmark snapshot/profile mismatch.")
    need(meta["seeds"]==[42,43,44],"Full benchmark must use seeds 42, 43, 44.")
    need(set(meta["cases"])=={"ordinary","curated","collection","strong","reference"},"Benchmark cases are incomplete.")
    need(not document["gate_failures"],"Strict optimizer benchmark has failed gates.")
    need(meta["min_gain"]==5 and meta["thresholds"]=={"max_seconds":30.0,"candidate_rate":.9,"tactical_improvement_rate":.5,"composition_change_rate":.5},
         "Strict benchmark thresholds changed; review before acceptance.")
    expected={(a,c,s) for a in ids for c in ("ordinary","curated","collection","strong") for s in meta["seeds"]}
    expected|={(a,"reference",s) for a in reference_ids for s in meta["seeds"]}
    rows=document["rows"]
    keys=[(r["army_id"],r["case"],r["seed"]) for r in rows]
    need(len(keys)==len(set(keys)) and set(keys)==expected,"Benchmark rows missing, duplicated or unexpected.")
    need(all(r["status"]=="passed" or (r["case"]=="collection" and r["status"]=="seed-unavailable") for r in rows),
         "Benchmark contains an unsuccessful required scenario.")
    return {"planned":len(rows),"passed":sum(r["status"]=="passed" for r in rows),
            "collection_seed_unavailable":sum(r["status"]=="seed-unavailable" for r in rows),
            "summary":document["summary"],"by_seed":document["by_seed"],"metadata":meta}


def publish(report, run_dir):
    lines=["# M7 local acceptance", "", f"Status: **{report['status']}**",
           f"Commit: {report.get('commit','unknown')}",f"Started: {report['started']}",
           f"Updated: {report['updated']}", f"Run evidence: {run_dir.relative_to(PROJECT).as_posix()}",
           f"Tracked working tree changes at start: {report.get('dirty', 'unknown')}", "",
           "| Stage | Status | Seconds |", "| --- | --- | ---: |"]
    for row in report["stages"]:
        lines.append(f"| {row['name']} | {row['status']} | {row.get('seconds','—')} |")
    lines+=["", "## Milestone regression coverage", "", "| Milestone | Passed | Failed | Skipped | Status |",
            "| --- | ---: | ---: | ---: | --- |"]
    for name,row in report.get("milestones",{}).items():
        lines.append(f"| {name} | {row['passed']} | {row['failed']} | {row['skipped']} | {row['status']} |")
    if "benchmark" in report:
        b=report["benchmark"]
        lines+=["", "## Strict full benchmark", "", f"Passed {b['passed']}/{b['planned']} planned scenarios; collection seed unavailable: {b['collection_seed_unavailable']}.",
                "", "| Case | Tested / planned | Meaningful tactical gain | p95 seconds |", "| --- | ---: | ---: | ---: |"]
        for case,s in b["summary"].items():
            lines.append(f"| {case} | {s['passed']}/{s['cases']} | {s['meaningful_tactical_improvement_rate']:.1%} | {s['p95_seconds']} |")
    if report.get("error"):
        lines+=["","## Failure","",report["error"]]
    lines+=["","## Remaining limitations","",*[f"- {s}" for s in LIMITS]]
    payload=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    markdown="\n".join(lines)+"\n"
    for root in (run_dir,PROJECT/".snapshot"):
        (root/"m7-acceptance.json").write_text(payload,encoding="utf-8")
        (root/"m7-acceptance.md").write_text(markdown,encoding="utf-8")


def main():
    root=PROJECT/".snapshot"
    run_dir=root/"verification-runs"/(datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid4().hex[:8])
    run_dir.mkdir(parents=True)
    report={"status":"running","started":stamp(),"updated":stamp(),"stages":[],"limitations":LIMITS}
    python=[sys.executable]
    npm=["cmd.exe","/d","/c","npm.cmd"] if os.name=="nt" else ["npm"]
    junit=run_dir/"pytest.xml"
    browser=run_dir/"browser.xml"
    snapshot_path=root/"snapshot.json"
    cache=Path(os.environ.get("INFINITY_LIST_BUILDER_CACHE",PROJECT/".source-cache")).resolve()
    environment={**os.environ,"PYTHONUNBUFFERED":"1","PLAYWRIGHT_JUNIT_OUTPUT_FILE":str(browser),
                 "INFINITY_LIST_BUILDER_SNAPSHOT":str(snapshot_path),"INFINITY_LIST_BUILDER_CACHE":str(cache)}
    stages=[
        ("Rebuild pinned snapshot",python+["-m","backend.import_data","--download","--cache",str(cache)]),
        ("Backend regression tests",python+["-m","pytest","-ra","--junitxml",str(junit)]),
        ("InfinityDB reference audit",python+["-m","backend.infinitydb_audit","--output",str(run_dir/"infinitydb")]),
        ("Frontend unit tests",npm+["--prefix","frontend","run","test"]),
        ("Frontend build and browser tests",npm+["--prefix","frontend","run","test:e2e","--","--reporter=line,junit"]),
        ("Local Army-code round-trip audit",python+["-m","backend.army_audit","--output",str(run_dir/"army-audit")]),
        ("Full strict optimizer benchmark",python+["-m","backend.optimizer_benchmark","--strict","--output",str(run_dir)]),
    ]
    for name,command in stages:
        report["stages"].append({"name":name,"status":"pending","command":command})
    try:
        report["commit"]=git("rev-parse","HEAD")
        report["dirty"]=bool(git("status","--porcelain","--untracked-files=no"))
        report["branch"]=git("rev-parse","--abbrev-ref","HEAD")
        report["origin_main"]=git("rev-parse","origin/main")
        need(report["commit"]==report["origin_main"],"Local HEAD differs from origin/main; acceptance must use the committed main revision.")
        publish(report,run_dir)
        for index,((name,command),row) in enumerate(zip(stages,report["stages"]),1):
            print(f"\n[{index}/{len(stages)}] {name}",flush=True)
            row.update(status="running",log=f"{index:02d}.log")
            report["updated"]=stamp()
            publish(report,run_dir)
            start=perf_counter()
            with (run_dir/row["log"]).open("w",encoding="utf-8",errors="replace") as log:
                with subprocess.Popen(command,cwd=PROJECT,env=environment,stdout=subprocess.PIPE,
                                      stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace") as child:
                    for line in child.stdout:
                        print(line,end="",flush=True)
                        log.write(line)
                    rc=child.wait()
            row.update(exit_code=rc,seconds=round(perf_counter()-start,3),status="passed" if rc==0 else "failed")
            # Keep the familiar report paths, without relying on them for acceptance.
            copies = {3:(run_dir/"infinitydb",root/"infinitydb"),
                      6:(run_dir/"army-audit",root/"verification-army-audit"),
                      7:(run_dir,root)}
            if index in copies:
                origin,destination=copies[index]
                destination.mkdir(parents=True,exist_ok=True)
                for artifact in origin.glob("*.json"):
                    if artifact.name!="m7-acceptance.json":
                        shutil.copy2(artifact,destination/artifact.name)
                for artifact in origin.glob("*.md"):
                    if artifact.name!="m7-acceptance.md":
                        shutil.copy2(artifact,destination/artifact.name)
            if index==2 and junit.exists():
                tests=junit_summary(junit)
                report["backend_tests"]={s:sum(t["status"]==s for t in tests) for s in ("passed","failed","skipped")}
                report["milestones"]=milestone_results(tests)
            need(rc==0,f"{name} exited with code {rc}. See {row['log']}.")
            if index==1:
                snapshot=read_json(snapshot_path)
                need(len(snapshot["armies"])==45,"Pinned snapshot does not contain all 45 registered armies.")
                report["snapshot"]=snapshot["revision"]
            elif index==2:
                need(junit.exists() and all(r["status"]=="passed" for r in report["milestones"].values()),
                     "One or more M7 regression modules did not execute all tests successfully.")
            elif index==3:
                audit=read_json(run_dir/"infinitydb/infinitydb-audit.json")
                need(audit["local_snapshot"]==snapshot["revision"] and audit["status"]=="matched" and
                     {r["army_id"] for r in audit["armies"]}=={int(k) for k in snapshot["armies"]},
                     "InfinityDB reference report incomplete or mismatched.")
                report["reference_audit"]={"status":audit["status"],"armies":len(audit["armies"])}
            elif index==5:
                tests=junit_summary(browser)
                need(any("M7 acceptance" in r["name"] and r["status"]=="passed" for r in tests),
                     "M7 browser acceptance case did not pass.")
                report["browser_tests"]={s:sum(t["status"]==s for t in tests) for s in ("passed","failed","skipped")}
            elif index==6:
                audit=read_json(run_dir/"army-audit/army-its-audit.json")
                need(len(audit)==45 and {r["army_id"] for r in audit}=={int(k) for k in snapshot["armies"]} and
                     all(r["local_roundtrip"]=="passed" and r["snapshot"]==snapshot["revision"] for r in audit),
                     "Local Army-code report incomplete or mismatched.")
                report["army_roundtrips"]=len(audit)
            elif index==7:
                references=read_json(PROJECT/"data/optimizer-reference-seeds.json")["rosters"]
                report["benchmark"]=verify_benchmark(read_json(run_dir/"optimizer-benchmark.json"),snapshot,
                                                     {r["army_id"] for r in references})
            report["updated"]=stamp()
            publish(report,run_dir)
        need(git("rev-parse","HEAD")==report["commit"],"HEAD changed during verification; rerun.")
        need(not report["dirty"] and not git("status","--porcelain","--untracked-files=no"),
             "Tracked working tree is modified; local tests ran, but acceptance of the exact committed revision requires a clean tree.")
        report["status"]="passed"
    except (Exception,KeyboardInterrupt) as exc:
        report["status"]="failed"
        report["error"]=f"{type(exc).__name__}: {exc}"
        for row in report["stages"]:
            if row["status"]=="running":
                row["status"]="failed"
        # A successful command can still fail its evidence validation.
        if "row" in locals() and row["status"]=="passed":
            row["status"]="evidence-failed"
        print(report["error"],file=sys.stderr)
    finally:
        report["updated"]=stamp()
        publish(report,run_dir)
    print(f"\nM7 acceptance: {report['status'].upper()}\nReports: {root/'m7-acceptance.md'}\nEvidence: {run_dir}",flush=True)
    return int(report["status"]!="passed")


if __name__=="__main__":
    raise SystemExit(main())
