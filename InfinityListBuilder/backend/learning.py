"""M7F: local, self-reported playtest evidence and opt-in bounded learning.

A game is a frozen copy of the played roster; later edits or deletion cannot
rewrite historical evidence. Wins/losses and subjective feedback are distinct.
Only repeated explicitly reported tactical gaps influence ranking.
"""
from collections import defaultdict
from datetime import date
from typing import Literal
from pydantic import Field, model_validator
from .models import ArmyList, Record

MODEL_VERSION = "m7f-v1"
Rating = Literal["effective","mixed","struggled"]
GAPS = {
    "attack": ("attack_routes", "Independent attack routes", 3),
    "orders": ("orders", "Flexible Regular Orders", 12),
    "scoring": ("specialist-domains", "Independent scoring domains", 3),
    "mobility": ("mobile-domains", "Mobile scoring domains", 3),
    "armour": ("anti_heavy", "Anti-heavy tools", 2),
    "evasion": ("msv2", "MSV2 counter capability", 2),
    "defense": ("dz_defense", "Deployment-zone protection", 2),
    "network": ("projection", "Network projection", 2),
    "command": ("chain_of_command", "Succession support", 2),
    "resilience": ("durable-domains", "Durable domains", 3),
}
ASSUMPTIONS = (
    "Self-reported results and observations are not controlled experiments. Win/loss rates are descriptive, not estimates of profile strength or causal effects.",
    "Every observation refers to the exact played profile or Fireteam composition. Multiple copies of a profile in one game count as one game of evidence.",
    "Only games from the same army, mission, roster snapshot and mission revision contribute to learning. Older games remain in history.",
    "A tactical gap must be explicitly reported in at least three distinct games and at least half of the eligible games. No gap is inferred from a loss alone.",
    "Learning is off by default and must be enabled for the exact army/mission scope. Explicit preference weights and intentional omissions take precedence.",
    "Learning adds only a small bounded personal ranking factor. It cannot change rules, locks, collection approvals, mission definitions, or curated ratings. Profile and Fireteam observations remain descriptive.",
)


class GameFeedback(Record):
    played_on: date
    opponent: str = Field(default="",max_length=120)
    initiative: Literal["first","second","unknown"] = "unknown"
    own_score: int = Field(ge=0,le=100)
    enemy_score: int = Field(ge=0,le=100)
    notes: str = Field(default="",max_length=6000)
    gaps: tuple[str,...] = ()
    troopers: dict[str,Rating] = Field(default_factory=dict)
    fireteams: dict[str,Rating] = Field(default_factory=dict)

    @model_validator(mode="after")
    def known_gaps(self):
        if len(set(self.gaps))!=len(self.gaps) or set(self.gaps)-GAPS.keys():
            raise ValueError("Select unique recognized tactical gaps.")
        return self


class GameResult(Record):
    id: str
    list_id: str
    recorded_at: str
    roster: ArmyList
    army_name: str
    mission_name: str
    mission_source_revision: str | None = None
    profile_names: dict[str,str]
    team_names: dict[str,str]
    validation: str
    points: int
    regular_orders: int
    feedback: GameFeedback

    @model_validator(mode="after")
    def validate_feedback_refs(self):
        if set(self.feedback.troopers)-{t.id for t in self.roster.troopers}:
            raise ValueError("Trooper feedback references a purchase outside the played roster.")
        if set(self.feedback.fireteams)-{t.id for t in self.roster.teams}:
            raise ValueError("Fireteam feedback references a team outside the played roster.")
        return self


class RecordGame(Record):
    expected_revision: int
    expected_library_revision: int
    feedback: GameFeedback


class CorrectGame(Record):
    expected_library_revision: int
    feedback: GameFeedback


class LearningChange(Record):
    expected_revision: int
    expected_library_revision: int
    enabled: bool


class Observations(Record):
    key: str
    name: str
    games: int
    effective: int
    mixed: int
    struggled: int


class Signal(Record):
    gap: str
    metric: str
    label: str
    games: int
    total_games: int
    weight: float
    active: bool
    reason: str


class LearningReport(Record):
    model_version: str = MODEL_VERSION
    scope: str
    enabled: bool
    total_games: int
    eligible_games: int
    excluded_games: int
    wins: int
    draws: int
    losses: int
    average_score: float | None
    average_enemy_score: float | None
    signals: tuple[Signal,...]
    profiles: tuple[Observations,...]
    fireteams: tuple[Observations,...]
    assumptions: tuple[str,...] = ASSUMPTIONS


def scope_key(draft):
    return f"army:{draft.army_id}:mission:{draft.mission}"


def eligible_games(state,draft,mission_revision=None):
    revision=mission_revision if mission_revision is not None else draft.mission_revision
    scoped=[g for g in state.games.values() if g.roster.army_id==draft.army_id and g.roster.mission==draft.mission]
    eligible=[g for g in scoped if g.roster.snapshot_revision==draft.snapshot_revision and
              (g.mission_source_revision or g.roster.mission_revision)==revision and g.roster.format_id==draft.format_id
              and g.roster.ruleset_id==draft.ruleset_id and g.validation in {"valid-for-supported-rules","unverified"}]
    return scoped,eligible


def team_key(team,roster):
    profiles={t.id:t.profile_id for t in roster.troopers}
    return team.family_id+"/"+team.formation+"/"+",".join(sorted(profiles[k] for k in team.member_ids if k in profiles))


def aggregate(games,kind):
    counts=defaultdict(lambda:[0,0,0])
    labels={}
    for g in games:
        grouped=defaultdict(list)
        if kind=="profile":
            troops={t.id:t for t in g.roster.troopers}
            for id_,rating in g.feedback.troopers.items():
                p=troops[id_].profile_id
                labels[p]=g.profile_names.get(p,p)
                grouped[p].append(rating)
        else:
            teams={t.id:t for t in g.roster.teams}
            for id_,rating in g.feedback.fireteams.items():
                t=teams[id_]
                key=team_key(t,g.roster)
                labels[key]=g.team_names.get(id_,t.family_id)+" · "+t.formation
                grouped[key].append(rating)
        for key,ratings in grouped.items():
            # Conflicting copies in a single game are mixed evidence.
            rating=ratings[0] if len(set(ratings))==1 else "mixed"
            counts[key][("effective","mixed","struggled").index(rating)]+=1
    return tuple(Observations(key=k,name=labels[k],games=sum(v),effective=v[0],mixed=v[1],struggled=v[2])
                 for k,v in sorted(counts.items(),key=lambda x:(-sum(x[1]),x[0])))


def signals_for(state,draft,preferences,preset=None,mission_revision=None):
    _,games=eligible_games(state,draft,mission_revision)
    enabled=state.learning_scopes.get(scope_key(draft),False)
    ignored=set(draft.intentional_omissions)|set(preferences.omissions or ())
    blocked=set(preferences.weights)
    if preset and preset.id.startswith("custom-"):
        blocked.update(preset.weights)
    result=[]
    for gap,(metric,label,_) in GAPS.items():
        n=sum(gap in g.feedback.gaps for g in games)
        if not n:
            continue
        repeated=n>=3 and 2*n>=len(games)
        conflict=metric in blocked or metric in ignored or (metric=="specialist-domains" or metric=="mobile-domains") and "specialists" in ignored
        weight=round(min(1.,n/max(1,len(games))),3) if repeated else 0.
        reason=("Explicit weight or omission takes precedence." if conflict else
                "Requires at least three games and half of eligible games." if not repeated else
                "Learning is disabled for this scope." if not enabled else "Repeated self-reported tactical gap.")
        result.append(Signal(gap=gap,metric=metric,label=label,games=n,total_games=len(games),weight=weight,
                             active=enabled and repeated and not conflict,reason=reason))
    return tuple(result)


def report(state,draft,preferences,preset=None,mission_revision=None):
    scoped,games=eligible_games(state,draft,mission_revision)
    wins=sum(g.feedback.own_score>g.feedback.enemy_score for g in games)
    draws=sum(g.feedback.own_score==g.feedback.enemy_score for g in games)
    return LearningReport(scope=scope_key(draft),enabled=state.learning_scopes.get(scope_key(draft),False),
        total_games=len(scoped),eligible_games=len(games),excluded_games=len(scoped)-len(games),
        wins=wins,draws=draws,losses=len(games)-wins-draws,
        average_score=round(sum(g.feedback.own_score for g in games)/len(games),2) if games else None,
        average_enemy_score=round(sum(g.feedback.enemy_score for g in games)/len(games),2) if games else None,
        signals=signals_for(state,draft,preferences,preset,mission_revision),profiles=aggregate(games,"profile"),
        fireteams=aggregate(games,"fireteam"))


def learned_factors(state,draft,proposed,before,after,preferences,preset,missions):
    if not state.learning_scopes.get(scope_key(draft),False):
        return ()
    mission,_=missions.resolve(draft)
    if not mission:
        return ()
    active=[s for s in signals_for(state,draft,preferences,preset,mission.revision) if s.active]
    if not active:
        return ()
    left=missions.metrics(draft,before)[2]
    right=missions.metrics(proposed,after)[2]
    rows=[]
    for s in active:
        cap=GAPS[s.gap][2]
        delta=min(cap,right.get(s.metric,0))-min(cap,left.get(s.metric,0))
        points=max(-2.,min(2.,delta*s.weight))
        if abs(points)>=.001:
            rows.append((points,f"Playtest evidence: {s.label} ({s.games}/{s.total_games} games reported gap; capped metric delta {delta:+g})"))
    # Bound absolute combined influence; no stacking many weak signals into
    # a dominating preference bonus.
    magnitude=sum(abs(p) for p,_ in rows)
    scale=min(1.,4/max(1.,magnitude))
    return tuple((round(p*scale,3),reason) for p,reason in rows)
