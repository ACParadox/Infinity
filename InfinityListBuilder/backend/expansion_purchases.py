"""Reviewed exceptions to the single-profile purchase model for pinned expansions."""

from collections import Counter, defaultdict
from decimal import Decimal

# These units have independently priced profiles that share one AVA or
# profile-specific limits. Never interpret an unknown dependency as a maximum.
DEPENDENCIES = {
    146: {201, 202}, 1843: {301, 306}, 597: {701, 703},
    1903: {101, 106, 701, 703}, 1896: {501, 502}, 1098: {501, 504},
}
PACKAGES = {
    721: {102}, 380: {401, 403, 902, 904}, 258: {301, 303, 306},
    1522: {301, 306}, 1551: {501, 502}, 1091: {501, 504}, 413: {501, 503},
}
# Rows sharing a slug have separate limits and matching identities.
CHART_GROUPS = {
    721: {"SCYLLA": 1, "CHARYBDIS FTO": 3},
    380: {"SCARFACE": 1, "CORDELIA TURNER": 3},
    146: {"KUANG SHI": 1, "CELESTIAL GUARD Monitor": 2},
    413: {"ZOE FTO": 1, "Π-WELL FTO": 2},
    1896: {"COYOTE": 1, "BAMBADROID": 3},
    1903: {"Pilot-X Team": 1},
    1551: {"JAZZ": 1},
}


def package_components(unit):
    """Only expose disabled components belonging to exact, enabled purchases."""
    uid = unit["id"]
    components = set()
    options = {(g["id"], o["id"]): o for g in unit["profileGroups"] for o in g["options"]}
    for package in unit["options"]:
        if package["disabled"]:
            continue
        n = package["id"]
        expected = {
            721: {(1, 7), (3, 1)}, 380: {(1, n), (3, 1)},
            258: {(1, 1), (2, 1)}, 1522: {(1, 1), (2, n)},
            1551: {(1, 1), (2, 1)} if n == 1 else {(1, 2)},
            1091: {(1, n), (2, n)}, 413: {(1, n), (2, 1)},
        }[uid]
        if Counter((e["group"], e["option"]) for e in package["includes"] for _ in range(e["q"])) != Counter(expected):
            raise ValueError(f"Unrecognized package {uid}/{n}")
        # Mounted and dismounted Zondnauts are two states of one purchase.
        paid = {(1, n)} if uid == 1091 else expected
        if sum(options[k]["points"] for k in paid) != package["points"]:
            raise ValueError(f"Package price mismatch for {uid}/{n}")
        # Mirage-5 carries its 2 SWC on the package, not either component.
        swc = sum(Decimal(options[k]["swc"]) for k in paid)
        if Decimal(package["swc"]) != swc + (2 if uid == 258 else 0):
            raise ValueError(f"Package SWC mismatch for {uid}/{n}")
        components.update(expected)
    return components


def mandatory_partners(army, profile_id):
    """Other independently paid rows of an explicitly reviewed mandatory pair.

    IDs are restricted to selectable profiles in this army. Standalone options,
    optional dependants and alternate forms are not mandatory pairs.
    """
    p = army.profiles[profile_id]
    uid, group, option = p.unit_id, p.group_id, p.option_id
    paired_groups = None
    allowed_first = None
    if uid in {258, 1522} and army.id in PACKAGES.get(uid, ()):
        paired_groups = (1, 2)
    elif uid == 1843 and army.id in DEPENDENCIES[uid]:
        paired_groups = (1, 2)
    elif uid == 1551 and army.id in PACKAGES[uid]:
        paired_groups, allowed_first = (1, 2), {1}
    elif uid == 413 and army.id in PACKAGES[uid]:
        paired_groups, allowed_first = (1, 2), {1, 2}
    elif uid == 721 and army.id == 102:
        paired_groups, allowed_first = (1, 3), {7}
    elif uid == 380 and army.id in PACKAGES[uid]:
        paired_groups = (1, 3)
    if not paired_groups or not p.slots or group not in paired_groups:
        return ()
    first, second = paired_groups
    if group == first and allowed_first is not None and option not in allowed_first:
        return ()
    other = second if group == first else first
    return tuple(sorted(q.id for q in army.profiles.values()
                        if q.unit_id == uid and q.group_id == other and q.slots
                        and (other != first or allowed_first is None or q.option_id in allowed_first)))


def mutual_usage(limit, purchased, counts):
    """Count selected profile groups only where the Army relation specifies them."""
    return sum(
        sum(p.unit_id == uid and p.group_id in limit.profile_groups[uid]
            for p in purchased.values()) if uid in limit.profile_groups else counts[uid]
        for uid in limit.unit_ids
    )


def validate_purchases(army, purchased, troopers, counts, report):
    """Check both directions of mandatory pairs before collapsing shared AVA."""
    groups = defaultdict(list)
    for key, profile in purchased.items():
        groups[profile.unit_id, troopers[key].group].append(profile)
    for (uid, group), members in groups.items():
        if army.id not in DEPENDENCIES.get(uid, ()) and army.id not in PACKAGES.get(uid, ()):
            continue
        n = Counter(p.group_id for p in members)

        def require(valid, reason):
            if not valid:
                report("purchase-dependency", "error", f"Group {group}: {reason}", str(uid))

        if uid in {258, 1522, 1843, 413, 1551}:
            paired = sum(p.group_id == 1 and not (uid == 413 and p.option_id == 3)
                         and not (uid == 1551 and p.option_id == 2) for p in members)
            require(paired == n[2], "Both paid components must be together in the same Combat Group.")
            counts[uid] -= n[2]
        elif uid == 1903:
            require(n[1] == 1 and n[2] <= 2, "RacerBots require Pilot-X and are limited to two.")
            counts[uid] -= n[2]
        elif uid == 1896:
            # Corregidor's pinned relation specifically restricts the parent
            # to options 7–9. The vanilla reference requires a same-group
            # Coyote but does not impose that option restriction.
            eligible = sum(p.group_id == 1 and (army.id == 501 or p.option_id in {7, 8, 9})
                           for p in members)
            require(n[3] <= eligible, "Each BambaDroid requires a separate eligible same-group Coyote.")
            counts[uid] -= n[3]
        elif uid == 146:
            require(n[1] <= 4 * n[2], "Each Monitor supports up to four Kuang Shi in its group.")
            counts[uid] -= n[1]
        elif uid == 597:
            require(2 <= len(members) <= 3 and len(n) == len(members),
                    "Posthumans require two or three distinct Proxy models together.")
            counts[uid] -= len(members) - 1
        elif uid == 1098:
            require(n[1] == 1 and n[2] <= 3, "A Puppet Master controls up to three PuppetBots.")
            counts[uid] -= n[2]
