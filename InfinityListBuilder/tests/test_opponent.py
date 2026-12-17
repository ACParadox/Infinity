"""M7E: pinned opponent profiles, minimax weapon choices and optimizer contract."""
from collections import Counter

import pytest
from fastapi.testclient import TestClient
from backend.advisor import Advisor
from backend.api import create_app
from backend.army_audit import representative
from backend.army_code import encode_army
from backend.combat import Combatant, duel
from backend.opponent import (OpponentSpec, resolve_opponent, opponent_report,
    robust_exchange, exchange_value, mode, OpponentReport)
from backend.optimizer import optimize, validate_save_gain
from backend.optimizer_benchmark import reference_source, validate_result
from test_optimizer import engine, limits


@pytest.mark.parametrize("preset",["armour","evasion","long-range","close-pressure","hacking","balanced"])
def test_explicit_presets_produce_bounded_deterministic_reports(snapshot,preset):
    source=reference_source(snapshot,302)
    before=source.model_dump_json()
    assessment=Advisor(snapshot).baseline(source)[1]
    context=resolve_opponent(OpponentSpec(preset=preset),snapshot)
    result=opponent_report(source,snapshot,assessment,context)
    assert result.source=="fictional preset"
    assert result==opponent_report(source,snapshot,assessment,context)
    assert 0<=result.score<=24
    assert result.threats
    for t in result.threats:
        if t.backup:
            assert t.active.domain!=t.backup.domain
        for route in (t.active,t.backup,t.reactive):
            if route:
                assert 0<=route.neutralize<=route.wound<=1
                assert 0<=route.incoming_wound<=1
                assert 0<=route.funded_utility<=max(0,route.utility)+.00002
                if route.available_orders is not None:
                    assert route.funded_utility==pytest.approx(max(0,route.utility)*min(1,route.available_orders/3),abs=.00002)
    assert source.model_dump_json()==before


def test_robust_exchange_is_best_worst_weapon_mode():
    shooter=Combatant(13,3,3,2)
    target=Combatant(12,2,3,1,mimetism=3)
    own=(mode("Heavy Machine Gun"),mode("Combi Rifle"))
    counters=(mode("Heavy Machine Gun"),mode("Combi Rifle"))
    chosen=robust_exchange(shooter,own,target,counters,24,True)
    oracle=max(min(exchange_value(duel(shooter,w,target,c,24,True)) for c in counters) for w in own)
    assert exchange_value(chosen)==pytest.approx(oracle)
    assert robust_exchange(shooter,(mode("Combi Rifle"),),target,counters,96,True) is None


@pytest.mark.parametrize("army_id",[302,702])
def test_exact_opponent_code_preserves_purchased_profile_counts(snapshot,army_id):
    enemy=reference_source(snapshot,army_id)
    context=resolve_opponent(OpponentSpec(army_code=encode_army(enemy,snapshot).code),snapshot)
    quantities=Counter(t.profile_id for t in enemy.troopers)
    assert context.source=="locally decoded Army code"
    assert 1<=len(context.threats)<=4
    assert all(quantities[t.id]==t.quantity and t.combatant.level==0 for t in context.threats)
    assert len({t.id for t in context.threats})==len(context.threats)


def test_invalid_code_rejected_without_fallback(snapshot):
    with pytest.raises(ValueError):
        resolve_opponent(OpponentSpec(army_code="not an Army code"),snapshot)


def test_opponent_optimization_reconciles_and_preserves_constraints(snapshot):
    source=representative(snapshot,107)
    collection=engine(snapshot)
    advisor=Advisor(snapshot)
    request=limits(source,collection,opponent=OpponentSpec(preset="armour"),opponent_weight=3,
                   include_tradeoffs=True)
    before=source.model_dump_json()
    result=optimize(source,request,snapshot,collection,advisor)
    validate_result(source,result,request,snapshot,collection,before)
    assert result.baseline.opponent_plan is not None
    assert result.baseline.opponent_quality==result.baseline.opponent_plan.score
    assert result.candidates
    for c in result.candidates:
        assert c.quality.opponent_plan is not None
        assert c.quality.opponent_quality==c.quality.opponent_plan.score
    validate_save_gain(source,result.candidates[0].draft,request,snapshot,collection,advisor)
    assert source.model_dump_json()==before


def test_opponent_preview_is_read_only(snapshot):
    source=reference_source(snapshot,302)
    with TestClient(create_app(snapshot,":memory:")) as client:
        created=client.post("/lists/import",json={"format":"infinity-list-builder","version":1,"draft":source.model_dump(mode="json")})
        assert created.status_code==201,created.text
        path="/lists/"+created.json()["id"]
        before=client.get(path).json()
        response=client.post(path+"/opponent-matchup",json={"preset":"evasion","distance":24})
        assert response.status_code==200,response.text
        assert OpponentReport.model_validate(response.json()).threats
        assert client.post(path+"/opponent-matchup",json={"army_code":"bad"}).status_code==409
        assert client.get(path).json()==before
