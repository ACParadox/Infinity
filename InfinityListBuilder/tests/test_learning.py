"""M7F: historical evidence, backward compatibility and bounded opt-in learning."""
from datetime import date
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from backend.api import create_app
from backend.learning import (GameFeedback, GameResult, aggregate, learned_factors,
                              report, scope_key, signals_for)
from backend.models import TacticalPreferences
from backend.missions import Missions
from backend.optimizer_benchmark import reference_source, services
from backend.personal import LibraryState


def game(draft,index,**updates):
    feedback=GameFeedback(played_on=date(2026,1,index+1),own_score=2,enemy_score=5,
                          gaps=("orders","scoring"),notes=f"Game {index}")
    values=dict(id=f"game-{index}",list_id="source",recorded_at=f"2026-01-{index+1:02d}T12:00:00Z",
        roster=draft,army_name="Reference",mission_name="All comers",profile_names={},team_names={},
        validation="valid-for-supported-rules",points=300,regular_orders=10,feedback=feedback)
    values.update(updates)
    return GameResult(**values)


def test_old_library_import_defaults_to_no_learning():
    state=LibraryState.model_validate({"version":1,"revision":0,"marks":{},"templates":{},"scopes":{},"presets":{}})
    assert state.games=={} and state.learning_scopes=={}


def test_scoped_evidence_threshold_and_explicit_precedence(snapshot):
    draft=reference_source(snapshot,302)
    prefs=TacticalPreferences()
    scope=scope_key(draft)
    games={g.id:g for g in (game(draft,i) for i in range(3))}
    # Distinct faction, older snapshot and mission revision do not count.
    stale=game(draft.model_copy(update={"snapshot_revision":"old"}),3)
    other=game(reference_source(snapshot,702),4)
    different_mission=game(draft.model_copy(update={"mission":"supplies","mission_revision":"old"}),5)
    games.update({g.id:g for g in (stale,other,different_mission)})
    state=LibraryState(games=games)
    result=report(state,draft,prefs)
    assert (result.total_games,result.eligible_games,result.excluded_games)==(4,3,1)
    assert result.losses==3 and not any(s.active for s in result.signals)
    enabled=state.model_copy(update={"learning_scopes":{scope:True}})
    assert all(s.active for s in signals_for(enabled,draft,prefs))
    blocked=TacticalPreferences(weights={"orders":0},omissions=("specialists",))
    assert not any(s.active for s in signals_for(enabled,draft,blocked))
    two=enabled.model_copy(update={"games":{k:v for k,v in games.items() if k!="game-2"}})
    assert not any(s.active for s in signals_for(two,draft,prefs))


def test_profile_feedback_is_per_game_not_per_model(snapshot):
    draft=reference_source(snapshot,302)
    from collections import Counter
    counts=Counter(t.profile_id for t in draft.troopers)
    key=next(k for k,n in counts.items() if n>1)
    a,b=[t.id for t in draft.troopers if t.profile_id==key][:2]
    feedback=GameFeedback(played_on=date(2026,1,1),own_score=5,enemy_score=5,
                          troopers={a:"effective",b:"struggled"})
    result=aggregate((game(draft,0,feedback=feedback),),"profile")
    assert len(result)==1
    assert result[0].games==1 and result[0].mixed==1
    invalid=feedback.model_copy(update={"troopers":{"missing":"effective"}})
    with pytest.raises(ValueError,match="outside the played roster"):
        game(draft,1,feedback=invalid)


def test_learned_factor_is_bounded_and_uses_saturated_metrics(snapshot):
    source=reference_source(snapshot,302)
    state=LibraryState(games={f"game-{i}":game(source,i) for i in range(3)},
                       learning_scopes={scope_key(source):True})
    class StubMissions:
        def resolve(self,draft):
            return SimpleNamespace(revision=source.mission_revision),None
        def metrics(self,draft,assessment):
            return (),(),assessment
    missions=StubMissions()
    before={"orders":8,"specialist-domains":1}
    after={"orders":18,"specialist-domains":8}
    rows=learned_factors(state,source,source,before,after,TacticalPreferences(),None,missions)
    assert len(rows)==2 and sum(abs(p) for p,_ in rows)<=4
    assert all(0<p<=2 and reason.startswith("Playtest evidence:") for p,reason in rows)
    assert not learned_factors(state,source,source,after,{"orders":22,"specialist-domains":10},TacticalPreferences(),None,missions)
    assert not learned_factors(state.model_copy(update={"learning_scopes":{}}),source,source,before,after,TacticalPreferences(),None,missions)


def test_planning_layer_uses_learning_only_when_enabled(snapshot):
    source=reference_source(snapshot,302)
    store,advisor,_=services(snapshot)
    try:
        planning=advisor.planning
        source=source.model_copy(update={"mission_revision":planning.missions.resolve(source)[0].revision})
        before=advisor.baseline(source)[1]
        # Exercise the real layer using a changed hypothetical assessment
        # with fewer flexible orders. No roster edits or legality claims.
        after=before.model_copy(update={"groups":tuple(g.model_copy(update={"flexible_regular":0}) for g in before.groups)})
        state=LibraryState(games={f"game-{i}":game(source,i) for i in range(3)})
        fit=SimpleNamespace(factors=())
        prefs=planning.preferences(source,state)
        off=planning.layers(source,source,before,after,fit,prefs,state)[1]
        on=planning.layers(source,source,before,after,fit,prefs,state.model_copy(update={"learning_scopes":{scope_key(source):True}}))[1]
        assert not any(reason.startswith("Playtest evidence:") for _,reason in off)
        assert any(p<0 and reason.startswith("Playtest evidence:") for p,reason in on)
    finally:
        store.close()


def test_api_history_survives_list_deletion_and_library_round_trip(snapshot,tmp_path):
    draft=reference_source(snapshot,302)
    database=tmp_path/"playtests.sqlite3"
    app=create_app(snapshot,database)
    with TestClient(app) as client:
        created=client.post("/lists/import",json={"format":"infinity-list-builder","version":1,"draft":draft.model_dump(mode="json")})
        assert created.status_code==201,created.text
        row=created.json()
        path="/lists/"+row["id"]
        before=client.get(path).json()
        revision=before["draft"]["revision"]
        library=client.get("/library/export").json()
        request={"expected_revision":revision,"expected_library_revision":library["revision"],
                 "feedback":{"played_on":"2026-01-01","own_score":6,"enemy_score":4,"gaps":["orders"],
                             "troopers":{draft.troopers[0].id:"effective"},
                             "fireteams":{draft.teams[0].id:"mixed"}}}
        saved=client.post(path+"/playtests",json=request)
        assert saved.status_code==201,saved.text
        state=saved.json()
        id_=next(iter(state["games"]))
        frozen=state["games"][id_]["roster"]
        assert frozen==before["draft"]
        assert client.get(path).json()==before
        assert client.post(path+"/playtests",json=request).status_code==409
        request["expected_library_revision"]=state["revision"]
        assert client.post(path+"/playtests",json=request).status_code==409
        toggle=client.put(path+"/playtests/learning",json={"expected_revision":revision,
            "expected_library_revision":state["revision"],"enabled":True})
        assert toggle.status_code==200,toggle.text
        state=toggle.json()
        correction={**request["feedback"],"own_score":4,"notes":"Corrected score"}
        changed=client.put("/library/playtests/"+id_,json={"expected_library_revision":state["revision"],"feedback":correction})
        assert changed.status_code==200,changed.text
        state=changed.json()
        assert state["games"][id_]["roster"]==frozen
        report_=client.get(path+"/playtests").json()["report"]
        assert report_["draws"]==1 and report_["enabled"]
        assert not any(s["active"] for s in report_["signals"])
        assert client.delete(path,params={"expected_revision":revision}).status_code==204
        exported=client.get("/library/export").json()
        assert exported["games"][id_]["roster"]==frozen
    app.state.store.close()
    reopened=create_app(snapshot,database)
    with TestClient(reopened) as client:
        assert client.get("/library/export").json()==exported
        removed=client.delete("/library/playtests/"+id_,params={"expected_library_revision":exported["revision"]})
        assert removed.status_code==200 and removed.json()["games"]=={}
    reopened.state.store.close()
    with TestClient(create_app(snapshot,":memory:")) as client:
        fresh=client.get("/library/export").json()
        restored=client.post("/library/import",params={"expected_revision":fresh["revision"]},json=exported)
        assert restored.status_code==200,restored.text
        assert restored.json()["games"][id_]["roster"]==frozen
        assert restored.json()["learning_scopes"]==exported["learning_scopes"]


def test_resolved_default_mission_revision_filters_legacy_games(snapshot):
    from backend.learning import eligible_games
    draft=reference_source(snapshot,302)
    mission=Missions(snapshot).resolve(draft)[0]
    draft=draft.model_copy(update={"mission_revision":None})
    old=game(draft,0)
    current=game(draft,1,mission_source_revision=mission.revision)
    stale=game(draft,2,mission_source_revision="stale")
    state=LibraryState(games={g.id:g for g in (old,current,stale)})
    assert eligible_games(state,draft,mission.revision)[1]==[current]
