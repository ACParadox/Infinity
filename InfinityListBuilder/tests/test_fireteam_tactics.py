"""M7C role fit, package accounting and read-only casualty comparisons."""
import pytest
from fastapi.testclient import TestClient
from backend.advisor import Advisor
from backend.api import create_app
from backend.army_audit import representative
from backend.capability_analysis import Conditions, assess
from backend.combat import combat_report
from backend.fireteam_tactics import structural_factors, team_report, detailed_report, DetailedReport
from backend.optimizer_benchmark import reference_source
from backend.order_economy import order_economy
from backend.rules import analyze


def value(size, level, roles, movement=0, points=50, preferred=3, **kwargs):
    factors,warnings=structural_factors(size,level,set(roles),movement,points,preferred,**kwargs)
    return sum(f.score for f in factors),{f.name:f.score for f in factors},warnings


def test_compact_complementary_team_beats_conflicted_oversized_team():
    compact, factors, _=value(3,2,("attack","specialist"))
    large, bad, warnings=value(5,5,("attack","specialist","aro","forward"),5,100)
    assert compact>large
    assert factors["complementary_roles"]>0
    assert bad["role_conflict"]<0 and bad["extra_members"]<0
    assert warnings
    assert value(4,4,("attack","specialist"),preferred=4)[0]>value(4,4,("attack","specialist"))[0]


def test_level_one_only_rewarded_for_demonstrated_fit():
    bare, factors, _=value(2,1,("attack",))
    purposeful, _, _=value(2,1,("attack","specialist"))
    assert bare<=0<purposeful
    assert "low_bonus" in factors
    assert value(2,2,("attack","specialist"),complementary=False)[0]<value(2,2,("attack","specialist"))[0]


@pytest.mark.parametrize("army_id",[302,702])
def test_reference_team_report_preserves_exact_level_and_points(snapshot,army_id):
    draft=reference_source(snapshot,army_id)
    before=draft.model_dump_json()
    official=analyze(draft,snapshot,complete=True)
    assessment=Advisor(snapshot).baseline(draft)[1]
    combat=combat_report(draft,snapshot,assessment)
    economy=order_economy(draft,snapshot,assessment,combat)
    report=team_report(draft,snapshot,assessment,combat,economy)
    assert report.teams
    assert {t.id:t.level for t in report.teams}=={t.id:t.level for t in official.teams}
    assert report.score==pytest.approx(sum(t.score for t in report.teams),abs=.001)
    for t in report.teams:
        assert t.points==sum(m.points for m in t.members)==t.lead_points+t.escort_points
        assert t.score==pytest.approx(sum(f.score for f in t.factors),abs=.001)
        assert 0<=t.funded_activations<=t.demanded_activations
    detailed=detailed_report(draft,snapshot,assessment)
    assert detailed.baseline==report
    for d in detailed.details:
        assert len(d.scenarios)==len(d.team.members)+1
        disband=d.scenarios[0]
        assert disband.level==0 and not disband.unavailable
        assert disband.disruption
        assert all(s.level<=d.team.level for s in d.scenarios)
        assert all(len(s.unavailable)==1 for s in d.scenarios[1:])
    assert draft.model_dump_json()==before


def test_disruption_removes_team_structural_value(snapshot):
    draft=reference_source(snapshot,302)
    team=draft.teams[0]
    assessment=assess(draft,snapshot,Conditions(disrupted_teams=(team.id,)))
    report=team_report(draft,snapshot,assessment)
    row=next(t for t in report.teams if t.id==team.id)
    assert row.level==0 and row.score==0 and not row.factors
    assert row.disruption


def test_no_fireteam_has_no_structural_bonus(snapshot):
    draft=representative(snapshot,107)
    report=team_report(draft,snapshot,Advisor(snapshot).baseline(draft)[1])
    assert report.score==0 and not report.teams


def test_read_only_fireteam_tactics_endpoint(snapshot):
    draft=reference_source(snapshot,302)
    with TestClient(create_app(snapshot,":memory:")) as client:
        created=client.post("/lists/import",json={"format":"infinity-list-builder","version":1,"draft":draft.model_dump(mode="json")})
        assert created.status_code==201,created.text
        route="/lists/"+created.json()["id"]
        before=client.get(route).json()
        response=client.get(route+"/fireteam-tactics")
        assert response.status_code==200,response.text
        report=DetailedReport.model_validate(response.json())
        assert report.details and report.baseline.teams
        assert client.get(route).json()==before
