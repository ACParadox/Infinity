"""Acceptance evidence must reject incomplete, stale, skipped or relaxed runs."""
import pytest
from backend.verification import junit_summary, milestone_results, verify_benchmark, MILESTONES


def test_m7_junit_gate_requires_all_modules_and_no_skips(tmp_path):
    path=tmp_path/"pytest.xml"
    path.write_text("<testsuites><testsuite>"+ "".join(
        f'<testcase classname="tests.{module}" name="test_example"/>' for module in MILESTONES.values()
    )+"</testsuite></testsuites>",encoding="utf-8")
    assert all(r["status"]=="passed" for r in milestone_results(junit_summary(path)).values())
    rows=junit_summary(path)
    rows[0]["status"]="skipped"
    assert milestone_results(rows)["M7A"]["status"]=="failed"
    assert milestone_results(rows[1:])["M7A"]["status"]=="failed"


def benchmark():
    ids=set(range(1,46))
    reference_ids={1,2}
    snapshot={"revision":"example","armies":{str(k):{} for k in ids}}
    rows=[{"army_id":a,"case":c,"seed":s,"status":"passed"}
          for a in sorted(ids) for c in ("ordinary","curated","collection","strong") for s in (42,43,44)]
    rows.extend({"army_id":a,"case":"reference","seed":s,"status":"passed"}
                for a in reference_ids for s in (42,43,44))
    document={"metadata":{"snapshot":"example","profile":"full","armies":sorted(ids),"seeds":[42,43,44],
        "cases":["ordinary","curated","collection","strong","reference"],"min_gain":5,
        "thresholds":{"max_seconds":30.,"candidate_rate":.9,"tactical_improvement_rate":.5,"composition_change_rate":.5}},
        "rows":rows,"gate_failures":[],"summary":{},"by_seed":{}}
    return document,snapshot,reference_ids


def test_full_benchmark_evidence_counts_collection_gaps():
    doc,snapshot,refs=benchmark()
    row=next(r for r in doc["rows"] if r["case"]=="collection")
    row["status"]="seed-unavailable"
    result=verify_benchmark(doc,snapshot,refs)
    assert result["planned"]==546 and result["passed"]==545 and result["collection_seed_unavailable"]==1


@pytest.mark.parametrize("problem",["stale","missing","duplicate","required_failure","relaxed","failed_gate","seed"])
def test_full_benchmark_rejects_incomplete_or_relaxed_evidence(problem):
    doc,snapshot,refs=benchmark()
    if problem=="stale":
        doc["metadata"]["snapshot"]="old"
    elif problem=="missing":
        doc["rows"].pop()
    elif problem=="duplicate":
        doc["rows"].append(doc["rows"][0])
    elif problem=="required_failure":
        doc["rows"][0]["status"]="seed-unavailable"
    elif problem=="relaxed":
        doc["metadata"]["thresholds"]["max_seconds"]=120.
    elif problem=="failed_gate":
        doc["gate_failures"]=["quality"]
    elif problem=="seed":
        doc["metadata"]["seeds"]=[42]
    with pytest.raises(ValueError):
        verify_benchmark(doc,snapshot,refs)
