"""Mission and personal weighting layered over the existing tactical rank."""

from .personal import effective_preferences
from .learning import learned_factors


SELECTORS = (("primary_profiles", "primary"), ("secondary_profiles", "secondary"), ("command_profiles", "command"))


class Planning:
    def __init__(self, missions, library):
        self.missions, self.library = missions, library

    def preferences(self, draft, state=None):
        state = state or self.library.read()
        mission, _ = self.missions.resolve(draft)
        if not mission:
            draft = draft.model_copy(update={"mission": "all-comers"})
        return effective_preferences(state, draft)

    def protected_context(self, draft, preferences):
        protection = (set(preferences.protection or ()) - set(draft.intentional_omissions)) | set(draft.protected_capabilities)
        omissions = ((set(preferences.omissions or ()) | set(draft.intentional_omissions)) - protection)
        return draft.model_copy(update={"protected_capabilities": tuple(sorted(protection)),
                                        "intentional_omissions": tuple(sorted(omissions))})

    def layers(self, draft, proposed, before, after, fit, preferences, state):
        mission, _ = self.missions.resolve(draft)
        weight_mission = mission.weights if mission else {}
        preset = self.missions.presets.get(draft.game_plan) or state.presets.get(draft.game_plan)
        weights = {**(preset.weights if preset else {}), **preferences.weights}
        classified = any(key.startswith("classified-") for key in weight_mission.keys() | weights.keys())
        mission_factors, personal_factors = [], []
        if weight_mission or weights:
            left = self.missions.metrics(draft, before, classified)[2]
            right = self.missions.metrics(proposed, after, classified)[2]
            ignored = set(draft.intentional_omissions)
            if "specialists" in ignored:
                ignored.update(("specialist-domains", "mobile-domains"))
            for source, setting, factors in ((mission.name if mission else "Mission", weight_mission, mission_factors),
                                             ("Game plan", weights, personal_factors)):
                for key, weight in sorted(setting.items()):
                    if key in ignored:
                        continue
                    delta = right.get(key, 0) - left.get(key, 0)
                    if abs(delta * weight) >= .001:
                        factors.append((round(delta * weight, 3), f"{source}: {key.replace('-', ' ').replace('_', ' ')} {delta:+g}"))
        if mission and mission.id == "firefight":
            redundancy = sum(item.points for item in fit.factors if item.reason.startswith("Succession support:"))
            if redundancy:
                mission_factors.append((-redundancy, "Firefight: open Lieutenant and scenario replacement reduce generic succession weighting"))
        if any((preferences.primary_profiles, preferences.secondary_profiles, preferences.command_profiles,
                preferences.favored_categories, preferences.favored_configurations, preferences.unwanted_configurations,
                preferences.group_roles, preferences.fireteam_size, preferences.organization not in {None, "either"})):
            def preference_points(army, assessment):
                p = {item.id: item.profile_id for item in army.troopers}
                coverage = {item.id: item.providers for item in assessment.coverage}
                result = {field: sum(p.get(id_) in (getattr(preferences, field) or ()) for id_ in (
                    assessment.command if role == "command" else [a.trooper_id for a in coverage.get(role, ())]))
                    for field, role in SELECTORS}
                selected = {id_ for b in army.blocks if (id_ := b.variant_id or (b.personal_source.path if b.personal_source else None))}
                result["favored category"] = sum(b.role.casefold() in (preferences.favored_categories or ()) and bool(b.member_ids)
                                                 for b in army.blocks)
                result["favored configuration"] = len(selected.intersection(preferences.favored_configurations or ())) * 2
                result["unwanted configuration"] = -len(selected.intersection(preferences.unwanted_configurations or ())) * 3
                result["preferred Combat Group"] = sum(bool(b.member_ids) and preferences.group_roles.get(b.role.casefold()) == b.group
                                                        for b in army.blocks)
                result["preferred Fireteam size"] = sum(len(t.member_ids) == preferences.fireteam_size for t in army.teams)
                if preferences.organization in {"independent", "linked"}:
                    result["preferred attack organization"] = sum(bool(a.team_id) == (preferences.organization == "linked")
                                                                  for a in coverage.get("attack_routes", ()))
                return result
            old, new = preference_points(draft, before), preference_points(proposed, after)
            personal_factors.extend((new[key] - old[key], f"Personal preference: {key.replace('_', ' ')}")
                                    for key in new if new[key] != old[key])
        personal_factors.extend(learned_factors(state,draft,proposed,before,after,preferences,preset,self.missions))
        return mission_factors, personal_factors
