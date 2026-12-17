"""M7D: read-only, mission-aware deployment and three-round planning.

Each round is an independent Order Count scenario, not a forecast. Reuse
M7A/B/C evidence and the authoritative local roster rules, never invent board
positions, successful objectives, or extra Orders.
"""
from typing import Literal
from pydantic import Field
from .models import Record, GamePlanNote
from .capability_analysis import Conditions, assess
from .combat import combat_report
from .order_economy import (Economy, Demand, planned_demands, available_resources,
                            evaluate_plan, providers)
from .fireteam_tactics import team_report
from .rules import analyze

MODEL_VERSION = "m7d-v1"
ASSUMPTIONS = (
    "Three independent illustrative player-turn budgets. No carried-over Orders, automatic casualties, arrivals, movement, successful attacks or objective completion.",
    "Default assumes every selected purchase contributes at Order Count. Explicitly select delayed deployment/hidden pieces and unavailable models for each round. A reserve placement is not an off-table deployment.",
    "Round 1 emphasizes opening routes; round 2 emphasizes mission progress; round 3 emphasizes scoring or preservation. Allocations compete for the same actual group-local and restricted Order resources.",
    "First-player strategic denial is optional and uses the existing M7B eligibility/counting assumptions, including Counterintelligence; second player does not receive this modeled denial.",
    "Deployment suggestions are role-based areas and priorities, not legal coordinates or actual line-of-fire, terrain, visibility, range, opponent or initiative predictions.",
    "Objective candidates establish profile eligibility only. Reach, state, timing, enemy actions, WIP rolls and mission-specific conditions remain to be checked on the table.",
)


class RoundInput(Record):
    delayed: tuple[str,...] = ()
    unavailable: tuple[str,...] = ()
    disrupted_teams: tuple[str,...] = ()
    strategos: bool = True


class PlanRequest(Record):
    expected_revision: int
    initiative: Literal["first","second"] = "first"
    opening_denial: bool = True
    rounds: tuple[RoundInput,RoundInput,RoundInput] = Field(default_factory=lambda:(RoundInput(),RoundInput(),RoundInput()))


class DeploymentEntry(Record):
    id: str
    name: str
    profile_id: str
    group: int
    domain: str
    role: str
    placement: str
    options: tuple[str,...]
    can_delay: bool
    opening_delayed: bool
    opening_unavailable: bool
    cautions: tuple[str,...]


class ObjectivePlan(Record):
    id: str
    name: str
    timing: str
    condition: str
    candidates: tuple[str,...]
    candidate_names: tuple[str,...]
    domains: int
    unknown: tuple[str,...]
    status: str
    emphasis: str


class TurnPlan(Record):
    round: int
    focus: str
    delayed: tuple[str,...]
    unavailable: tuple[str,...]
    disrupted_teams: tuple[str,...]
    denial: dict[int,int]
    economy: Economy
    objectives: tuple[ObjectivePlan,...]
    attack_lead: str | None
    backup: str | None
    fireteam_quality: float
    priorities: tuple[str,...]
    warnings: tuple[str,...]


class DeploymentPlan(Record):
    model_version: str = MODEL_VERSION
    revision: int
    mission_name: str
    mission_revision: str | None
    mission_warning: str | None
    initiative: str
    deployment_rules: tuple[str,...]
    mission_rules: tuple[str,...]
    entries: tuple[DeploymentEntry,...]
    reserve_candidate: str | None
    turns: tuple[TurnPlan,...]
    notes: tuple[GamePlanNote,...]
    assumptions: tuple[str,...] = ASSUMPTIONS


DEPLOYMENT_SKILLS = ("Forward Deployment","Infiltration","Combat Jump","Parachutist","Hidden Deployment","Impersonation")
DELAY_SKILLS = {"Combat Jump","Parachutist","Hidden Deployment"}
SCORING_MISSIONS = {"supplies","domination","specialist-intensive","zone-control","objective-extraction","classified-coverage"}
SCORING_OBJECTIVES = {"boxes","consoles","specialists","quadrants"}


def check_input(draft, snapshot, request):
    if request.expected_revision != draft.revision:
        raise ValueError("List changed; refresh the deployment plan.")
    if draft.snapshot_revision!=snapshot.revision or draft.army_id not in snapshot.armies or draft.format_id not in snapshot.formats:
        raise ValueError("Open the original roster snapshot before planning.")
    army=snapshot.armies[draft.army_id]
    troops={t.id:t for t in draft.troopers}
    teams={t.id for t in draft.teams}
    delayable={k for k,t in troops.items() if t.profile_id in army.profiles and
               any(army.profiles[t.profile_id].has(s) for s in DELAY_SKILLS)}
    for row in request.rounds:
        if set(row.delayed)-delayable:
            raise ValueError("Delayed deployment requires a supported Airborne/Hidden Deployment profile.")
        if set(row.unavailable)-troops.keys() or set(row.disrupted_teams)-teams:
            raise ValueError("Scenario references a missing trooper or Fireteam.")
        if set(row.delayed)&set(row.unavailable):
            raise ValueError("A purchase cannot be both delayed and unavailable in the same round.")
        if any(len(v)!=len(set(v)) for v in (row.delayed,row.unavailable,row.disrupted_teams)):
            raise ValueError("Scenario references must be unique.")
    return delayable


def deployment_entries(draft,snapshot,assessment,combat,opening,delayable):
    army=snapshot.armies[draft.army_id]
    role_sets={key:{p.trooper_id for p in providers(assessment,feature)} for key,feature in (
        ("attacker","attack_routes"),("aro","dedicated_aro"),("specialist","specialists"),
        ("screen","midfield"),("guard","dz_defense"),("technical","hackers"))}
    linked={k:t.id for t in assessment.teams if t.level for k in t.survivors}
    entries=[]
    for t in sorted(draft.troopers,key=lambda t:(t.group,t.id)):
        p=army.profiles.get(t.profile_id)
        if not p or not p.slots or t.parent_id:
            continue
        key=t.id
        options=tuple(s for s in DEPLOYMENT_SKILLS if p.has(s))
        cautions=[]
        if key in assessment.command:
            role,placement="command","Protected deployment position; maintain access without unnecessary exposure."
        elif key==combat.primary:
            role,placement="primary","Protected approach to a useful engagement lane; preserve access to group Orders."
        elif key==combat.secondary or key in role_sets["attacker"]:
            role,placement="backup attack","Alternate approach or counterattack lane; avoid the primary's failure domain where possible."
        elif key in role_sets["aro"]:
            role,placement="ARO","Conditional defensive lane with a retreat/reposition option; avoid exposing every defensive piece."
        elif key in role_sets["specialist"]:
            role,placement="scoring","Protected route toward eligible mission objectives; check contact and deployment restrictions."
        elif key in role_sets["screen"] or key in role_sets["guard"]:
            role,placement="screen","Cover likely approaches to vulnerable command, support and scoring pieces."
        elif key in role_sets["technical"]:
            role,placement="technical","Protected network/support position; actual range and line of fire must be checked."
        else:
            role,placement="order/support","Protected deployment area; preserve Orders and avoid redundant exposure."
        if key in linked:
            cautions.append("Keep the linked members within applicable formation/coherency rules; separate roles may need different routes.")
        if options:
            cautions.append("Verify the actual deployment skill requirements, permitted zones and rolls before placement.")
        if max(p.statline.mov)==0:
            cautions.append("No printed movement: do not assign a mobile approach or reserve attack role.")
        if p.unresolved:
            cautions.append("Profile has unresolved data; recommendation is provisional.")
        entries.append(DeploymentEntry(id=key,name=p.name,profile_id=p.id,group=t.group,domain=linked.get(key,key),
            role=role,placement=placement,options=options,can_delay=key in delayable,
            opening_delayed=key in opening.delayed,opening_unavailable=key in opening.unavailable,cautions=tuple(cautions)))
    return tuple(entries)


def objectives_for(draft,mission_report,assessment,round_number):
    absent=set(assessment.unavailable)
    result=[]
    for c in mission_report.objectives:
        eligible=tuple(sorted((p for p in c.providers if p.id not in absent),
                              key=lambda p:(-p.flexible_orders,"mobile" not in p.traits,p.id)))
        unknown=tuple(p.id for p in c.unknown if p.id not in absent)
        timing=c.objective.timing
        emphasis=("Contest/verify before this round ends." if "Each" in timing else
                  "Confirm actual scoring condition before game end." if round_number==3 else
                  "Prepare access and preserve eligible pieces for later scoring.")
        result.append(ObjectivePlan(id=c.objective.id,name=c.objective.name,timing=timing,condition=c.objective.condition,
            candidates=tuple(p.id for p in eligible),candidate_names=tuple(p.name for p in eligible),
            domains=len({p.domain for p in eligible}),unknown=unknown,
            status="eligible" if eligible else "unknown" if unknown else "missing",emphasis=emphasis))
    return tuple(result)


def turn_demands(draft,snapshot,assessment,combat,mission_id,objectives,round_number):
    base=planned_demands(draft,snapshot,assessment,combat)
    # Keep one activation ledger. Alter task emphasis rather than layering
    # an independent mission budget on top of the same Orders.
    scoring=mission_id in SCORING_MISSIONS
    attack_qty=(4,3,2)[round_number-1] if scoring else (4,4,3)[round_number-1]
    score_qty=(2,3,4)[round_number-1] if scoring else (2,2,2)[round_number-1]
    rows=[]
    objective_ids={k for o in objectives if o.id in SCORING_OBJECTIVES and o.status=="eligible" for k in o.candidates}
    troops={t.id:t for t in draft.troopers}
    army=snapshot.armies[draft.army_id]
    spec=providers(assessment,"specialists")
    for d in base:
        if d.role=="primary":
            d=d.model_copy(update={"quantity":attack_qty,"weight":4 if round_number==1 or not scoring else 3})
        elif d.role=="backup":
            d=d.model_copy(update={"quantity":2,"weight":3 if round_number<3 or not scoring else 2})
        elif d.role=="scoring":
            # Prefer mission-eligible Specialists when the sourced objective
            # has such candidates, without inventing eligibility for others.
            choices=[p for p in spec if p.group==d.group and p.trooper_id in objective_ids]
            if choices:
                selected=max(choices,key=lambda p:(army.profiles[p.profile_id].statline.wip,p.trooper_id))
                d=d.model_copy(update={"id":f"scoring:{d.group}:{selected.domain}","domain":selected.domain,
                    "recipients":(selected.trooper_id,),"names":(selected.name,)})
            d=d.model_copy(update={"quantity":score_qty,"weight":4 if scoring and round_number>=2 else 3})
        rows.append(d)
    # Zone-control objective may be contested by non-specialists. Budget
    # one actual activation in a group with a distinct eligible provider,
    # using the same allocation mechanism and no imaginary point gain.
    if mission_id=="domination" and "zone_control" not in draft.intentional_omissions:
        zone=next((o for o in objectives if o.id=="quadrants"),None)
        membership={k:t.id for t in assessment.teams if t.level for k in t.survivors}
        occupied={d.domain for d in rows}
        if zone:
            for group in assessment.groups:
                choices=[k for k in zone.candidates if k in troops and troops[k].group==group.id
                         and membership.get(k,k) not in occupied
                         and max(army.profiles[troops[k].profile_id].statline.mov)>0]
                if not choices:
                    continue
                k=max(choices,key=lambda k:(army.profiles[troops[k].profile_id].points,k))
                domain=membership.get(k,k)
                rows.append(Demand(id=f"position:{group.id}:{domain}",role="position",group=group.id,domain=domain,
                    recipients=(k,),names=(army.profiles[troops[k].profile_id].name,),quantity=1,weight=3))
                occupied.add(domain)
    return tuple(rows)


def opening_allocation(draft,snapshot,assessment,demands,enabled):
    baseline=evaluate_plan(demands,available_resources(draft,snapshot,assessment),assessment.groups)
    if not enabled:
        return {},baseline
    eligible=sum(g.flexible_regular+g.irregular+
                 sum(r.quantity for r in g.restricted if r.kind=="tactical") for g in assessment.groups)
    if eligible<=10:
        return {},baseline
    army=snapshot.armies[draft.army_id]
    counter=any(t.id not in assessment.unavailable and t.profile_id in army.profiles and
                army.profiles[t.profile_id].has("Counterintelligence") for t in draft.troopers)
    pools={g.id:g.flexible_regular for g in assessment.groups}
    amount=min(1 if counter else 2,sum(pools.values()))
    options=[]
    for a in range(amount+1):
        removed={1:a,2:amount-a}
        if all(n<=pools.get(k,0) for k,n in removed.items()):
            e=evaluate_plan(demands,available_resources(draft,snapshot,assessment,removed),assessment.groups)
            options.append((e.score,a,removed,e))
    if not options or not amount:
        return {},baseline
    _,_,removed,e=min(options,key=lambda x:(x[0],x[1]))
    return {k:n for k,n in removed.items() if n},e


def build_plan(draft,snapshot,missions,request):
    delayable=check_input(draft,snapshot,request)
    official=analyze(draft,snapshot)
    baseline=assess(draft,snapshot,official=official)
    base_combat=combat_report(draft,snapshot,baseline)
    mission,warning=missions.resolve(draft)
    mission_id=mission.id if mission else "all-comers"
    entries=deployment_entries(draft,snapshot,baseline,base_combat,request.rounds[0],delayable)
    army=snapshot.armies[draft.army_id]
    opening_available={e.id for e in entries if not e.opening_delayed and not e.opening_unavailable
                       and e.role!="command" and max(army.profiles[e.profile_id].statline.mov)>0}
    reserve=next((k for k in (base_combat.primary,base_combat.secondary) if k in opening_available),None)
    turns=[]
    notes=[]
    entry_names={e.id:e.name for e in entries}
    for n,row in enumerate(request.rounds,1):
        absent=tuple(dict.fromkeys((*row.delayed,*row.unavailable)))
        value=assess(draft,snapshot,Conditions(unavailable=absent,disrupted_teams=row.disrupted_teams,
                    strategos=row.strategos),official)
        combat=combat_report(draft,snapshot,value)
        mr=missions.report(draft,value)
        objectives=objectives_for(draft,mr,value,n)
        demands=turn_demands(draft,snapshot,value,combat,mission_id,objectives,n)
        removed,economy=opening_allocation(draft,snapshot,value,demands,n==1 and request.initiative=="first" and request.opening_denial)
        team=team_report(draft,snapshot,value,combat,economy)
        focus=("Open routes and preserve scoring pieces","Advance eligible objectives and maintain backup routes","Finish scoring and preserve required survivors")[n-1]
        priorities=[focus]
        if n==1 and request.initiative=="second":
            priorities.insert(0,"Expect an enemy first turn; prioritize protected deployment and survival before your activation.")
        if combat.primary:
            priorities.append("Primary attack option: "+entry_names.get(combat.primary,combat.primary)+". Confirm a viable engagement before spending.")
        if combat.secondary:
            priorities.append("Independent backup: "+entry_names.get(combat.secondary,combat.secondary)+".")
        mission_focus = {
            "supplies": ("Identify reachable boxes and protect eligible carriers.",
                         "Review box retrieval and safe extraction routes.",
                         "Verify the sourced carrier conditions and protect retained boxes."),
            "domination": ("Plan quadrant contesting before the round closes.",
                           "Reassess contested quadrants and available console specialists.",
                           "Verify final quadrant control and console eligibility."),
            "firefight": ("Protect Specialists and command; choose a favorable opening engagement.",
                          "Review attack routes and remaining Specialists.",
                          "Preserve surviving Specialists and verify the final casualty objectives."),
            "annihilation": ("Choose an opening engagement without unnecessarily exposing valuable pieces.",
                             "Review surviving attack routes and recovery options.",
                             "Preserve surviving points and verify enemy casualty objectives."),
        }
        if mission_id in mission_focus:
            priorities.append(mission_focus[mission_id][n-1])
        priorities.extend(o.name+": "+o.emphasis for o in objectives)
        warnings=[*economy.warnings,*value.critical]
        if value.legality in {"illegal","unverified","incomplete"}:
            warnings.append(f"Roster validation status: {value.legality}; plan is advisory and does not establish legality.")
        if warning:
            warnings.append(warning)
        if row.delayed:
            warnings.append("Delayed purchases contribute no modeled Orders or objective eligibility this round; arrival costs and timing are not simulated.")
        if any(o.status!="eligible" for o in objectives):
            warnings.append("One or more mission objectives lack confirmed available profile eligibility.")
        if not combat.primary:
            warnings.append("No supported available primary gunfighter in this scenario.")
        turns.append(TurnPlan(round=n,focus=focus,delayed=row.delayed,unavailable=row.unavailable,
            disrupted_teams=row.disrupted_teams,denial=removed,economy=economy,objectives=objectives,
            attack_lead=combat.primary,backup=combat.secondary,fireteam_quality=team.score,
            priorities=tuple(priorities),warnings=tuple(dict.fromkeys(warnings))))
        text="\n".join((f"Mission: {mission.name if mission else draft.mission}; source revision: {mission.revision if mission else 'unavailable'}.",
            "Independent Order Count scenario; not a forecast.",
            "Delayed: "+(", ".join(entry_names.get(k,k) for k in row.delayed) or "none"),
            "Unavailable: "+(", ".join(entry_names.get(k,k) for k in row.unavailable) or "none"),
            "Disrupted teams: "+(", ".join(row.disrupted_teams) or "none"),
            "Strategic denial: "+(", ".join(f"G{g}: {qty}" for g,qty in removed.items()) or "none"),
            "Strategos conversion: "+("enabled" if row.strategos else "declined"),
            *priorities,f"Illustrative budget: {economy.funded_total}/{economy.demand_total} activations funded.",
            *(f"G{g.group}: {g.flexible} flexible, {g.reserve} reserve, {g.deficit} unfunded." for g in economy.groups),
            *(f"G{d.group} {d.role}: {', '.join(d.names)} — {sum(a.quantity for a in economy.allocations if a.demand==d.id)}/{d.quantity} activations funded." for d in demands),*warnings))
        refs=tuple(sorted({k for d in demands for k in d.recipients}|set(absent)))
        notes.append(GamePlanNote(section=f"M7D Round {n} ({request.initiative})",text=text[:6000],trooper_ids=refs))
    deploy_text="\n".join((f"Initiative: {request.initiative}; mission: {mission.name if mission else draft.mission}.",
        *(f"G{e.group} {e.name}: {e.placement}"+(" [delayed]" if e.opening_delayed else " [unavailable]" if e.opening_unavailable else "") for e in entries)))
    notes.insert(0,GamePlanNote(section="M7D Deployment",text=deploy_text[:6000],trooper_ids=tuple(e.id for e in entries)))
    return DeploymentPlan(revision=draft.revision,mission_name=mission.name if mission else draft.mission,
        mission_revision=mission.revision if mission else None,mission_warning=warning,initiative=request.initiative,
        deployment_rules=mission.deployment if mission else (),mission_rules=mission.special_rules if mission else (),
        entries=entries,reserve_candidate=reserve,turns=tuple(turns),notes=tuple(notes))
