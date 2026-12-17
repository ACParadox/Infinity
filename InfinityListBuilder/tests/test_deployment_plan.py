"""M7D regression: scenario isolation, conserved resources, sourced objectives."""
from collections import Counter

import pytest
from fastapi.testclient import TestClient
from backend.api import create_app
from backend.army_audit import representative
from backend.deployment_plan import PlanRequest, RoundInput, build_plan, DeploymentPlan
from backend.missions import Missions
from backend.models import GamePlanNote
from backend.optimizer_benchmark import reference_source


def conserve(economy):
    resources={r.id:r for r in economy.resources}
    demands={d.id:d for d in economy.demands}
    spent=Counter()
    funded=Counter()
    for a in economy.allocations:
        resource,demand=resources[a.resource],demands[a.demand]
        assert not resource.excluded
        if resource.kind=="regular":
            assert resource.group==demand.group
        else:
            assert set(resource.recipients)&set(demand.recipients)
        spent[resource.id]+=a.quantity
        funded[demand.id]+=a.quantity
    assert all(n<=resources[k].quantity for k,n in spent.items())
    assert all(n<=demands[k].quantity for k,n in funded.items())
    assert sum(spent.values())==economy.funded_total
    assert economy.funded_total+economy.unmet_total==economy.demand_total
    assert all(g.reserve==g.flexible-g.regular_used>=0 for g in economy.groups)


def mission_list(draft,missions,mission):
    return draft.model_copy(update={"mission":mission,"mission_revision":missions.missions[mission].revision})


@pytest.mark.parametrize("army_id",[302,702])
def test_plan_is_deterministic_and_conserves_each_round(snapshot,army_id):
    draft=reference_source(snapshot,army_id)
    missions=Missions(snapshot)
    draft=mission_list(draft,missions,"supplies")
    before=draft.model_dump_json()
    request=PlanRequest(expected_revision=draft.revision,initiative="second")
    plan=build_plan(draft,snapshot,missions,request)
    assert plan==build_plan(draft,snapshot,missions,request)
    assert [t.round for t in plan.turns]==[1,2,3]
    assert len(plan.notes)==4
    assert all(not t.denial for t in plan.turns)
    assert all(t.objectives[0].id=="boxes" and t.objectives[0].timing=="End of game" for t in plan.turns)
    assert plan.turns[-1].objectives[0].emphasis.startswith("Confirm")
    for t in plan.turns:
        conserve(t.economy)
    scoring=[sum(d.quantity for d in t.economy.demands if d.role=="scoring") for t in plan.turns]
    assert scoring[0]<=scoring[1]<=scoring[2]
    assert draft.model_dump_json()==before


def test_unavailability_is_explicit_and_not_carried_to_next_round(snapshot):
    draft=reference_source(snapshot,302)
    missions=Missions(snapshot)
    draft=mission_list(draft,missions,"domination")
    team=draft.teams[0]
    lost=team.member_ids[0]
    baseline=build_plan(draft,snapshot,missions,PlanRequest(expected_revision=draft.revision,initiative="second"))
    changed=build_plan(draft,snapshot,missions,PlanRequest(expected_revision=draft.revision,initiative="second",
        rounds=(RoundInput(unavailable=(lost,),disrupted_teams=(team.id,)),RoundInput(),RoundInput())))
    first=changed.turns[0]
    assert lost not in {k for d in first.economy.demands for k in d.recipients}
    assert all(lost not in o.candidates for o in first.objectives)
    assert all(lost!=r.provider for r in first.economy.resources)
    assert changed.turns[1:]==baseline.turns[1:]
    assert first.objectives[0].timing=="Each Game Round"
    conserve(first.economy)


def test_opening_denial_only_first_player_first_round(snapshot):
    draft=reference_source(snapshot,302)
    missions=Missions(snapshot)
    first=build_plan(draft,snapshot,missions,PlanRequest(expected_revision=draft.revision))
    no_denial=build_plan(draft,snapshot,missions,PlanRequest(expected_revision=draft.revision,opening_denial=False))
    second=build_plan(draft,snapshot,missions,PlanRequest(expected_revision=draft.revision,initiative="second"))
    lost=sum(first.turns[0].denial.values())
    assert lost in (0,1,2)
    assert sum(g.flexible for g in first.turns[0].economy.groups)+lost==sum(g.flexible for g in no_denial.turns[0].economy.groups)
    assert all(not t.denial for t in second.turns+first.turns[1:])
    assert first.turns[1:]==no_denial.turns[1:]


def test_delay_uses_actual_profile_skill_and_rejects_invalid_input(snapshot):
    draft=reference_source(snapshot,702)
    army=snapshot.armies[draft.army_id]
    missions=Missions(snapshot)
    # Steel Phalanx reference contains the two Netrods; if the source
    # changes, find an actual deployment-dependent purchased profile.
    eligible=[t for t in draft.troopers if any(army.profiles[t.profile_id].has(s) for s in
              ("Combat Jump","Parachutist","Hidden Deployment"))]
    assert eligible, "Reference roster must contain a deployment-dependent purchase"
    selected=eligible[0].id
    plan=build_plan(draft,snapshot,missions,PlanRequest(expected_revision=draft.revision,
        opening_denial=False,rounds=(RoundInput(delayed=(selected,)),RoundInput(),RoundInput())))
    assert next(e for e in plan.entries if e.id==selected).opening_delayed
    assert all(selected not in d.recipients for d in plan.turns[0].economy.demands)
    assert all(r.provider!=selected for r in plan.turns[0].economy.resources)
    for row in (RoundInput(delayed=("missing",)),RoundInput(unavailable=("missing",)),
                RoundInput(disrupted_teams=("missing",)),RoundInput(delayed=(selected,),unavailable=(selected,)),
                RoundInput(unavailable=(selected,selected))):
        with pytest.raises(ValueError):
            build_plan(draft,snapshot,missions,PlanRequest(expected_revision=draft.revision,rounds=(row,RoundInput(),RoundInput())))
    with pytest.raises(ValueError,match="List changed"):
        build_plan(draft,snapshot,missions,PlanRequest(expected_revision=draft.revision+1))


def test_all_registered_armies_plan_resource_conservation(snapshot):
    missions=Missions(snapshot)
    for army_id in snapshot.armies:
        draft=representative(snapshot,army_id,search_supported=True)
        result=build_plan(draft,snapshot,missions,PlanRequest(expected_revision=draft.revision))
        assert len(result.turns)==3
        for turn in result.turns:
            conserve(turn.economy)


def test_preview_and_explicit_note_save_are_revision_safe(snapshot):
    draft=reference_source(snapshot,302)
    draft=draft.model_copy(update={"game_notes":(GamePlanNote(section="Personal",text="Keep this note"),)})
    with TestClient(create_app(snapshot,":memory:")) as client:
        created=client.post("/lists/import",json={"format":"infinity-list-builder","version":1,"draft":draft.model_dump(mode="json")})
        assert created.status_code==201,created.text
        path="/lists/"+created.json()["id"]
        before=client.get(path).json()
        rev=before["draft"]["revision"]
        response=client.post(path+"/deployment-plan",json={"expected_revision":rev})
        assert response.status_code==200,response.text
        report=DeploymentPlan.model_validate(response.json())
        assert client.get(path).json()==before
        notes=before["draft"]["game_notes"]+[n.model_dump(mode="json") for n in report.notes]
        saved=client.put(path+"/mission",json={"expected_revision":rev,"notes":notes})
        assert saved.status_code==200,saved.text
        after=saved.json()["draft"]
        assert after["game_notes"]==notes
        assert after["troopers"]==before["draft"]["troopers"]
        assert after["teams"]==before["draft"]["teams"]
        assert client.post(path+"/deployment-plan",json={"expected_revision":rev}).status_code==409
