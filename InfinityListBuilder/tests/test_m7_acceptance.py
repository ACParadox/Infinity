"""Cross-milestone M7 acceptance with isolated synthetic evidence.

Exercise all registered armies and representative cross-faction optimization
without modifying the real personal library, collection or curated data.
"""
import math
from datetime import date
from types import SimpleNamespace

import pytest
from backend.advisor import Advisor
from backend.army_audit import representative
from backend.army_code import encode_army
from backend.combat import combat_report
from backend.deployment_plan import build_plan, PlanRequest
from backend.fireteam_tactics import team_report
from backend.learning import GameFeedback, GameResult, scope_key
from backend.opponent import OpponentSpec, resolve_opponent, opponent_report
from backend.optimizer import OptimizationRequest, optimize, validate_save_gain, same_purchases
from backend.optimizer_benchmark import services, reference_source, validate_result
from backend.order_economy import order_economy
from backend.rules import analyze
from backend.generator import regular
from test_order_economy import assert_conservation


def test_all_armies_cross_model_acceptance(snapshot):
    assert len(snapshot.armies)==45
    store,advisor,collection=services(snapshot)
    try:
        missions=advisor.planning.missions
        for army_id in sorted(snapshot.armies):
            draft=representative(snapshot,army_id,search_supported=True)
            original=draft.model_dump_json()
            assessment=advisor.baseline(draft)[1]
            combat=combat_report(draft,snapshot,assessment,all_profiles=True)
            economy=order_economy(draft,snapshot,assessment,combat)
            teams=team_report(draft,snapshot,assessment,combat,economy)
            assert_conservation(economy)
            assert all(math.isfinite(v) for v in (combat.score,economy.score,teams.score))
            # Opponent-specific preview for every supported army at three
            # materially different range/pressure combinations.
            for preset,distance in (("armour",24),("evasion",32),("close-pressure",8)):
                context=resolve_opponent(OpponentSpec(preset=preset,distance=distance),snapshot)
                result=opponent_report(draft,snapshot,assessment,context)
                assert 0<=result.score<=24, (army_id,preset)
                for threat in result.threats:
                    if threat.backup:
                        assert threat.backup.domain!=threat.active.domain
            plan=build_plan(draft,snapshot,missions,PlanRequest(expected_revision=draft.revision))
            assert len(plan.turns)==3
            for turn in plan.turns:
                assert_conservation(turn.economy)
            assert draft.model_dump_json()==original
    finally:
        store.close()


@pytest.mark.parametrize("army_id,enemy_id,preset",[(103,702,"armour"),(107,302,"evasion"),
                                                      (302,702,"close-pressure"),(702,302,"long-range")])
def test_opponent_optimization_end_to_end(snapshot,army_id,enemy_id,preset):
    store,advisor,collection=services(snapshot)
    try:
        source=representative(snapshot,army_id,search_supported=True)
        official=analyze(source,snapshot,complete=True)
        before=source.model_dump_json()
        enemy=reference_source(snapshot,enemy_id)
        # Both real roster-code and fictional preset paths participate in
        # final candidate ranking, not just a read-only matchup report.
        code=encode_army(enemy,snapshot).code if army_id in (103,302) else None
        spec=OpponentSpec(preset=preset,army_code=code,distance=16 if army_id==302 else 24)
        request=OptimizationRequest(expected_revision=source.revision,expected_inventory_revision=collection.revision,
            min_points=0,min_orders=0,count=2,neighborhoods=2,refill_attempts=1,include_tradeoffs=True,
            allow_tentative=True,opponent=spec,opponent_weight=2,seed=43)
        result=optimize(source,request,snapshot,collection,advisor)
        validate_result(source,result,request,snapshot,collection,before)
        assert result.baseline.opponent_plan is not None
        assert result.candidates, f"No comparison candidates for {army_id}"
        for candidate in result.candidates:
            assert candidate.quality.opponent_plan is not None
            assert candidate.quality.opponent_quality==candidate.quality.opponent_plan.score
            validate_save_gain(source,candidate.draft,request,snapshot,collection,advisor)
        assert source.model_dump_json()==before
        # Zero opponent weight cannot alter generic search ranking or proposals.
        generic=request.model_copy(update={"opponent":None,"opponent_weight":0,"group_only":True})
        neutral=generic.model_copy(update={"opponent":spec})
        a=optimize(source,generic,snapshot,collection,advisor)
        b=optimize(source,neutral,snapshot,collection,advisor)
        assert a.baseline.total==b.baseline.total
        assert [c.quality.total for c in a.candidates]==[c.quality.total for c in b.candidates]
        assert all(same_purchases(source,c.draft) for c in b.candidates)
    finally:
        store.close()


def test_learning_opt_in_does_not_modify_source_or_explicit_preferences(snapshot):
    store,advisor,collection=services(snapshot)
    try:
        source=reference_source(snapshot,302)
        mission=advisor.planning.missions.resolve(source)[0]
        source=source.model_copy(update={"mission_revision":mission.revision})
        initial=source.model_dump_json()
        library=advisor.planning.library
        records={}
        for index in range(3):
            key=f"synthetic-acceptance-{index}"
            records[key]=GameResult(id=key,list_id="fixture",recorded_at="2026-01-01T00:00:00Z",
                roster=source,army_name="Caledonia",mission_name=mission.name,profile_names={},team_names={},
                validation="valid-for-supported-rules",points=300,regular_orders=regular(analyze(source,snapshot)),
                feedback=GameFeedback(played_on=date(2026,1,index+1),own_score=2,enemy_score=6,gaps=("orders",)))
        state=library.change(0,lambda s:s.model_copy(update={"games":records}))
        before=advisor.baseline(source)[1]
        after=before.model_copy(update={"groups":tuple(g.model_copy(update={"flexible_regular":0}) for g in before.groups)})
        planning=advisor.planning
        prefs=planning.preferences(source,state)
        fit=SimpleNamespace(factors=())
        assert not any("Playtest evidence:" in reason for _,reason in planning.layers(source,source,before,after,fit,prefs,state)[1])
        enabled=library.change(state.revision,lambda s:s.model_copy(update={"learning_scopes":{scope_key(source):True}}))
        learned=[(p,r) for p,r in planning.layers(source,source,before,after,fit,prefs,enabled)[1] if r.startswith("Playtest evidence:")]
        assert learned and -4<=sum(p for p,_ in learned)<0
        blocked=prefs.model_copy(update={"weights":{**prefs.weights,"orders":0}})
        assert not any(r.startswith("Playtest evidence:") for _,r in planning.layers(source,source,before,after,fit,blocked,enabled)[1])
        assert source.model_dump_json()==initial
    finally:
        store.close()
