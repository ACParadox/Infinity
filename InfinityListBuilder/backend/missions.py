"""Sourced roster qualification and advisory mission metrics."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from .capability_analysis import Assessment, FEATURES, profile_names
from .models import ArmyList, Profile, Record, Snapshot

SPECIALISTS = {"doctor", "engineer", "forward observer", "hacker", "paramedic",
               "specialist operative", "chain of command"}
DEVICES = {"hacking device", "hacking device plus", "killer hacking device", "evo hacking device"}
DEPLOYMENT = {"infiltration", "forward deployment", "combat jump", "parachutist", "hidden deployment"}
METRICS = {"specialist-domains", "mobile-domains", "zone-domains", "durable-domains", "command-safety",
           "concentration", "orders", "classified-covered", "classified-redundant", "scoring-order-access"}


class Objective(Record):
    id: str
    name: str
    description: str
    points: tuple[int, ...]
    timing: str
    any_of: tuple[tuple[str, ...], ...]  # Outer OR combines groups of AND requirements.
    condition: str
    trait: str | None = None


class Mission(Record):
    id: str
    name: str
    category: Literal["introductory", "generic"]
    ruleset: str
    revision: str
    formats: tuple[str, ...]
    objectives: tuple[Objective, ...]
    weights: dict[str, float]
    deployment: tuple[str, ...]
    special_rules: tuple[str, ...]
    classified: str | None
    sources: tuple[str, ...]
    verification: str
    uncertainties: tuple[str, ...]


class Deck(Record):
    id: str
    name: str
    revision: str
    status: str
    source: str
    objectives: tuple[Objective, ...]


class Preset(Record):
    id: str
    name: str
    weights: dict[str, float]


class MissionData(Record):
    version: Literal[1]
    sources: dict[str, str]
    missions: tuple[Mission, ...]
    presets: tuple[Preset, ...]
    decks: tuple[Deck, ...]


class Runner(Record):
    id: str
    profile: str
    name: str
    group: int
    domain: str
    traits: tuple[str, ...]
    evidence: tuple[str, ...]
    dependencies: tuple[str, ...]
    flexible_orders: int


class Coverage(Record):
    objective: Objective
    providers: tuple[Runner, ...]
    unknown: tuple[Runner, ...]
    domains: int
    status: Literal["eligible", "unknown", "missing"]


class MissionReport(Record):
    mission: Mission | None
    warning: str | None
    objectives: tuple[Coverage, ...]
    deck: Deck
    classified: tuple[Coverage, ...]
    covered: int
    redundant: int
    specialist_routes: int
    mobile_routes: int
    zone_routes: int
    scoring_groups: tuple[int, ...]
    tactics: tuple[str, ...]


def qualification(requirements: tuple[tuple[str, ...], ...], facts: set[str], unknown: set[str]):
    if any(set(branch) <= facts for branch in requirements):
        return True
    if any(set(branch) <= facts | unknown for branch in requirements):
        return None
    return False


def profile_facts(profile: Profile, attack: bool):
    facts = {name.casefold() for name in profile_names(profile)}
    facts.add("trooper")
    if facts & DEVICES:
        facts.add("hacker")
    if facts & SPECIALISTS:
        facts.add("scenario-specialist")
    if any(x.startswith("multispectral visor") for x in facts):
        facts.add("msv")
    if profile.orders.get("LIEUTENANT"):
        facts.add("lieutenant")
    if (category := {4: "veteran", 5: "elite"}.get(profile.category_id)):
        facts.add(category)
    if (troop := {2: "mi", 3: "hi"}.get(profile.troop_type)):
        facts.add(troop)
    if attack:
        facts.add("attack")
    if any("cc weapon" in name and "para cc weapon" not in name for name in facts):
        facts.add("damaging-cc")
    unknown = {"datatracker"}
    if "hacker" in facts:
        if facts.intersection({"hacking device", "hacking device plus"}):
            facts.add("spotlight")
        elif not facts & DEVICES or any("upgrade" in entry.lower() for entry in profile.unresolved):
            unknown.add("spotlight")
    if profile.category_id is None:
        unknown.update(("veteran", "elite"))
    return facts, unknown


class Missions:
    def __init__(self, snapshot: Snapshot, path: Path | None = None):
        path = path or Path(__file__).resolve().parents[1] / "data/missions.json"
        self.data = MissionData.model_validate_json(path.read_bytes())
        self.snapshot = snapshot
        self.missions = {m.id: m for m in self.data.missions}
        self.decks = {d.id: d for d in self.data.decks}
        self.presets = {p.id: p for p in self.data.presets}
        if any(len(index) != len(items) for index, items in ((self.missions, self.data.missions),
                  (self.decks, self.data.decks), (self.presets, self.data.presets))):
            raise ValueError("Mission, deck and preset IDs must be unique.")
        if any(not m.sources or (set(m.sources) - self.data.sources.keys()) or m.classified and m.classified not in self.decks
               for m in self.data.missions) or any(d.source not in self.data.sources for d in self.data.decks):
            raise ValueError("Mission source or classified deck is missing.")
        self.facts = lru_cache(maxsize=512)(self._facts)

    def resolve(self, draft: ArmyList, selected: str | None = None):
        mission = self.missions.get(selected or draft.mission)
        if not mission or draft.format_id not in mission.formats:
            return None, "The saved mission or game format has no available source preset."
        if selected is None and ((draft.mission_revision and mission.revision != draft.mission_revision)
                                or (not draft.mission_revision and draft.mission != "all-comers")):
            return None, "The saved mission source revision is unavailable. Explicitly reselect a source to evaluate this army."
        return mission, None

    def _facts(self, army: int, profile: str, attack: bool):
        p = self.snapshot.armies[army].profiles[profile]
        return profile_facts(p, attack)

    def runners(self, draft: ArmyList, assessment: Assessment):
        army = self.snapshot.armies[draft.army_id]
        linked = {member: team.id for team in assessment.teams if team.level for member in team.survivors}
        groups = {g.id: g.flexible_regular for g in assessment.groups}
        selected = {item.id: item for item in draft.troopers}
        attack = {p.trooper_id for coverage in assessment.coverage if coverage.id == "attack_routes"
                  for p in coverage.providers}
        for t in draft.troopers:
            profile = army.profiles.get(t.profile_id)
            if not profile or not profile.slots or t.parent_id:
                continue
            has_gun = bool(profile.troop_type in {3, 4, 8} or profile.statline.bs >= 12 and any(
                word in name.casefold() for word in ("spitfire", "sniper", "machine gun", "feuerbach", "red fury")
                for name in profile_names(profile)))
            facts, unknown = self.facts(draft.army_id, profile.id, t.id in attack or has_gun)
            moves = facts & DEPLOYMENT
            durable = profile.statline.wounds >= 2 or profile.statline.arm >= 4
            # Immobile order generators (such as Netrods) can have mandatory Combat Jump.
            # Deployment evidence is not evidence of post-deployment mobility.
            mobile = max(profile.statline.mov) > 0 and (max(profile.statline.mov) >= 15 or bool(moves))
            traits = [*sorted(moves), *(["mobile"] if mobile else []),
                      *(["durable"] if durable else []), *(["attack"] if "attack" in facts else []),
                      *(["damaging close combat"] if "damaging-cc" in facts else [])]
            dependencies = []
            if t.id in linked:
                dependencies.append("Shares a Fireteam failure domain.")
            if moves & {"combat jump", "parachutist", "hidden deployment"}:
                dependencies.append("Position and deployment state must permit the objective action.")
            if groups.get(t.group, 0) == 0:
                dependencies.append("No flexible Regular Orders in this Combat Group.")
            assistants = [s.id for s in selected.values() if s.parent_id == t.id]
            if assistants:
                dependencies.append("Associated Servants: " + ", ".join(assistants)
                                    + ". Only cards explicitly allowing them may use Servant delivery.")
            if durable and facts & SPECIALISTS:
                recovery = "engineer" if profile.statline.structure else "doctor"
                if any(other.id != t.id and other.profile_id in army.profiles and
                       recovery in self.facts(draft.army_id, other.profile_id, False)[0]
                       for other in selected.values()):
                    dependencies.append(f"{recovery.title()} support is present. Reach is conditional.")
            yield Runner(id=t.id, profile=profile.id, name=profile.name, group=t.group,
                         domain=linked.get(t.id, t.id), traits=tuple(traits),
                         evidence=tuple(sorted(facts & (SPECIALISTS | DEVICES | {"lieutenant", "spotlight", "nco", "veteran", "elite",
                                                                                 "mi", "hi", "d-charges", "sensor", "msv",
                                                                                 "biometric visor", "medikit", "gizmokit"}))),
                         dependencies=tuple(dependencies), flexible_orders=groups.get(t.group, 0)), facts, unknown

    @staticmethod
    def coverage(objectives, entries):
        results = []
        for objective in objectives:
            eligible, unknown = [], []
            for runner, facts, gaps in entries:
                result = qualification(objective.any_of, facts, gaps)
                if result is True:
                    eligible.append(runner)
                elif result is None:
                    unknown.append(runner)
            results.append(Coverage(objective=objective, providers=tuple(eligible), unknown=tuple(unknown),
                                    domains=len({p.domain for p in eligible}),
                                    status="eligible" if eligible else "unknown" if unknown else "missing"))
        return tuple(results)

    def metrics(self, draft: ArmyList, assessment: Assessment, classified=False):
        entries = tuple(self.runners(draft, assessment))
        specialists = [r for r, facts, _ in entries if "scenario-specialist" in facts]
        mobile = {"mobile"}
        durable = {"durable"}
        metrics = {key: len(c.independent_domains) if c.independent_domains else min(1, len(c.providers)) * .5
                   for c in assessment.coverage for key in (c.id,) if c.status != "omitted"}
        # Firefight rewards airborne tactical access, not a static beacon that must jump.
        # Retain the deployment trait and Order dependency in the underlying advisor.
        metrics["airborne"] = len({r.domain for r, _, _ in entries
                                   if "mobile" in r.traits and {"combat jump", "parachutist"}.intersection(r.traits)
                                   and "airborne" not in draft.intentional_omissions})
        metrics.update({
            "specialist-domains": len({r.domain for r in specialists}),
            "mobile-domains": len({r.domain for r in specialists if mobile.intersection(r.traits)}),
            "zone-domains": len({r.domain for r, _, _ in entries if (mobile | durable).intersection(r.traits)}),
            "durable-domains": len({r.domain for r, _, _ in entries if durable.intersection(r.traits)}),
            "command-safety": sum(int("durable" in r.traits) - int(r.id != r.domain)
                                  - int(r.id == draft.exposed_lieutenant) for r, facts, _ in entries
                                  if "lieutenant" in facts),
            "concentration": max((t.points for t in assessment.teams if t.level), default=0) / 50,
            "orders": sum(g.flexible_regular for g in assessment.groups),
            "scoring-order-access": sum(max(r.flexible_orders for r in specialists if r.domain == domain)
                                        for domain in {r.domain for r in specialists}) / 4,
        })
        if classified:
            coverage = self.coverage(self.decks["archive-2023"].objectives, entries)
            metrics.update({"classified-covered": sum(c.domains > 0 for c in coverage),
                            "classified-redundant": sum(c.domains > 1 for c in coverage)})
        return entries, specialists, metrics

    def report(self, draft: ArmyList, assessment: Assessment, selected=None, deck=None):
        mission, warning = self.resolve(draft, selected)
        deck = self.decks.get(deck or (mission.classified if mission else None) or "archive-2023")
        if deck is None:
            raise ValueError("Choose an available classified reference.")
        entries, specialists, stats = self.metrics(draft, assessment)
        coverage = self.coverage(deck.objectives, entries)
        tactics = []
        if mission and mission.id in {"supplies", "domination", "firefight", "specialist-intensive"}:
            tactics.append(f"{len(specialists)} eligible Specialists in {stats['specialist-domains']} independent domains.")
            if mission.id != "firefight":
                tactics.append(f"{stats['mobile-domains']} of those domains have mobility or deployment advantages.")
            if stats["specialist-domains"] <= 1:
                tactics.append("Specialist eligibility is missing or concentrated in one failure domain.")
        if mission and mission.id in {"domination", "zone-control"}:
            tactics.append(f"{stats['zone-domains']} independent domains have a durability or mobility indicator. Quadrant control depends on position and enemy Victory Points.")
        if mission and mission.id in {"annihilation", "firefight", "attrition"}:
            tactics.append(f"{len(assessment.attack_routes)} assigned independent attack routes. Review recovery support and linked point concentration.")
        if mission and mission.id == "firefight":
            tactics.append("Lieutenant concealment does not hide the identity in this scenario. Consider how an exposed or linked Lieutenant survives.")
        if mission and mission.id == "supplies":
            aids = [r.name for r, facts, _ in entries if facts.intersection({"doctor", "engineer", "attack"})]
            tactics.append("Review carrier protection, recovery and extraction. Relevant purchased support: "
                           + (", ".join(dict.fromkeys(aids)) or "none identified") + ".")
        return MissionReport(mission=mission, warning=warning, deck=deck, classified=coverage,
                             objectives=self.coverage(mission.objectives, entries) if mission else (),
                             covered=sum(c.domains > 0 for c in coverage), redundant=sum(c.domains > 1 for c in coverage),
                             specialist_routes=stats["specialist-domains"], mobile_routes=stats["mobile-domains"],
                             zone_routes=stats["zone-domains"], scoring_groups=tuple(sorted({r.group for r in specialists})),
                             tactics=tuple(tactics))
