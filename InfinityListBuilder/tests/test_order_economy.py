"""M7B resource conservation, priority matching and group-only integration."""
from types import SimpleNamespace
from collections import Counter

from fastapi.testclient import TestClient

from backend.advisor import Advisor
from backend.api import create_app
from backend.army_audit import representative
from backend.order_economy import Demand, Resource, evaluate_plan, order_economy
from backend.optimizer import optimize, same_purchases, preserves_locks
from test_optimizer import engine, limits


def task(name, group, recipients, quantity=1, weight=3):
    return Demand(id=name,role=name,group=group,domain=name,recipients=recipients,
                  names=recipients,quantity=quantity,weight=weight)


def resource(name, group, kind="regular", quantity=1, recipients=(), excluded=None):
    return Resource(id=name,group=group,kind=kind,quantity=quantity,recipients=recipients,excluded=excluded)


def groups():
    return tuple(SimpleNamespace(id=g,slots=5,irregular=0) for g in (1,2))


def test_shared_lieutenant_resource_and_local_regular_pool():
    demands=(task("primary",1,("a",),2,4),task("backup",2,("b",),2,3))
    resources=(resource("regular:1",1,quantity=1),resource("regular:2",2,quantity=0),
               resource("lt",1,"lieutenant",1,("a","b")))
    plan=evaluate_plan(demands,resources,groups())
    assert plan.funded_total==2
    assert plan.restricted_used==1
    assert plan.groups[0].funded==2
    assert plan.groups[1].funded==0


def test_augmenting_path_reassigns_shared_order_to_other_group():
    demands=(task("primary",1,("a",),1,4),task("backup",2,("b",),1,3))
    resources=(resource("regular:1",1),resource("regular:2",2,quantity=0),
               resource("lt",1,"lieutenant",1,("a","b")))
    plan=evaluate_plan(demands,resources,groups())
    assert plan.funded_total==2
    assert {(a.demand,a.resource) for a in plan.allocations}=={("primary","regular:1"),("backup","lt")}


def test_personal_order_not_flexible_and_excluded_resource_not_spent():
    demands=(task("primary",1,("a",),2,4),task("backup",2,("b",),1,3))
    resources=(resource("regular:1",1,quantity=0),resource("regular:2",2,quantity=2),
               resource("ta",1,"tactical",1,("other",)),
               resource("imp",1,"impetuous",1,("a",),"excluded"))
    plan=evaluate_plan(demands,resources,groups())
    assert plan.funded_total==1
    assert plan.groups[0].deficit==2
    assert plan.groups[1].reserve==1
    assert plan.restricted_used==0


def assert_conservation(plan):
    resources={r.id:r for r in plan.resources}
    demands={d.id:d for d in plan.demands}
    spent=Counter()
    funded=Counter()
    for a in plan.allocations:
        r,d=resources[a.resource],demands[a.demand]
        assert not r.excluded
        assert r.group==d.group if r.kind=="regular" else set(r.recipients)&set(d.recipients)
        spent[r.id]+=a.quantity
        funded[d.id]+=a.quantity
    assert all(n<=resources[k].quantity for k,n in spent.items())
    assert all(n<=demands[k].quantity for k,n in funded.items())
    assert sum(spent.values())==plan.funded_total
    assert plan.demand_total==plan.funded_total+plan.unmet_total
    assert all(g.reserve==g.flexible-g.regular_used for g in plan.groups)


def test_all_armies_order_resource_conservation(snapshot):
    advisor=Advisor(snapshot)
    for army_id in snapshot.armies:
        source=representative(snapshot,army_id,search_supported=True)
        plan=order_economy(source,snapshot,advisor.baseline(source)[1])
        assert_conservation(plan)


def test_group_only_optimization_preserves_purchases(snapshot):
    source=representative(snapshot,107)
    collection=engine(snapshot)
    request=limits(source,collection,group_only=True,include_tradeoffs=True)
    result=optimize(source,request,snapshot,collection,Advisor(snapshot))
    assert result.neighborhoods==0
    assert result.candidates
    for c in result.candidates:
        assert same_purchases(source,c.draft)
        assert preserves_locks(source,c.draft,snapshot)
        assert c.analysis.points==result.baseline_analysis.points
        assert_conservation(c.quality.order_plan)


def test_read_only_order_economy_api(snapshot):
    source=representative(snapshot,107)
    with TestClient(create_app(snapshot,":memory:")) as client:
        created=client.post("/lists/import",json={"format":"infinity-list-builder","version":1,"draft":source.model_dump(mode="json")})
        assert created.status_code==201,created.text
        route="/lists/"+created.json()["id"]
        before=client.get(route).json()
        result=client.get(route+"/order-economy")
        assert result.status_code==200,result.text
        from backend.order_economy import EconomyReport
        report=EconomyReport.model_validate(result.json())
        assert_conservation(report.baseline)
        for scenario in report.scenarios:
            assert_conservation(scenario.economy)
        assert client.get(route).json()==before
