"""Main-section Infinity Army N5 code exchange; independent of persistence and UI.

The ordinary layout and Steel Phalanx compound record are captured in the
repository's Army audit tests. Other unit-level package keys are derived from
reviewed enabled options of the pinned Army payload, not guessed from labels.
This is an interoperability candidate codec, not the official ITS validator.
"""
from base64 import b64decode, b64encode
from binascii import Error
from collections import Counter
from io import BytesIO
from urllib.parse import quote, unquote, urlsplit

from .edits import new_draft, preview
from .models import ArmyList, CombatGroup, Edit, Record, Snapshot, Trooper
from .rules import analyze

OFFICIAL = "https://infinitytheuniverse.com/army/list/"
MAX_INPUT = 32768
NOTICE = ("Army codes preserve roster purchases, name and Combat Groups only. "
          "Fireteams, blocks, mission, notes, locks, proxy approvals and collection assignments "
          "are not exchanged. Paid peripheral controller links are reconstructed only "
          "when exactly one compatible controller exists in the Combat Group. Keep native JSON "
          "for a complete backup.")
CANDIDATE = "Candidate code for the pinned roster. Run I.T.S. Check in official Infinity Army."


class ArmyCodeExport(Record):
    code: str
    url: str
    warnings: tuple[str, ...]
    points: int
    swc_spent: str
    swc_bonus: str
    slots: int


def integer(value):
    if not 0 <= value < 32768:
        raise ValueError("Army code integer is out of range.")
    return bytes((value,)) if value < 128 else bytes((128 | (value >> 8), value & 255))


def string(value):
    raw = value.encode("utf-8")
    return integer(len(raw)) + raw


def read_bytes(data, count):
    raw = data.read(count)
    if len(raw) != count:
        raise ValueError("Truncated Army code.")
    return raw


def read_integer(data):
    first = read_bytes(data, 1)[0]
    if first < 128:
        return first
    value = ((first & 127) << 8) | read_bytes(data, 1)[0]
    if value < 128:
        raise ValueError("Noncanonical Army code integer.")
    return value


def read_string(data):
    try:
        return read_bytes(data, read_integer(data)).decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Army code contains invalid UTF-8.") from exc


def payload(value):
    value = value.strip()
    if not value or len(value) > MAX_INPUT:
        raise ValueError("Enter a nonempty Army code or official list URL.")
    if "://" in value:
        url = urlsplit(value)
        if (url.scheme != "https" or url.netloc not in {"infinitytheuniverse.com", "www.infinitytheuniverse.com"}
                or not url.path.startswith("/army/list/")):
            raise ValueError("Use an official Infinity Army list URL or its code.")
        value = url.path[len("/army/list/"):]
    try:
        return BytesIO(b64decode(unquote(value), validate=True))
    except (Error, ValueError) as exc:
        raise ValueError("Invalid Base64 Army code.") from exc


def wire_index(army):
    packages = {tuple(map(int, key.split("/"))): tuple(ids)
                for key, ids in army.army_code_packages.items()}
    from .expansion_purchases import PACKAGES
    required = {p.unit_id for p in army.profiles.values() if p.slots and (
        army.id in PACKAGES.get(p.unit_id, ()) or (army.id, p.unit_id) in {(702, 721), (909, 380)})}
    if required - {key[0] for key in packages}:
        raise ValueError("This snapshot lacks reviewed Army purchase keys. Rebuild the pinned snapshot before Army exchange.")
    grouped = {id_ for ids in packages.values() for id_ in ids}
    index = dict(packages)
    ambiguous = set()
    for p in army.profiles.values():
        # The independently captured Steel Phalanx FTO option is valid
        # both solo and as a member of the group-zero pair.
        if not (p.slots or p.servant or p.puppet or p.cyberplug) or (p.id in grouped and p.id != "702/721/1/1/7"):
            continue
        key = (p.unit_id, p.group_id, p.option_id)
        if key in index:
            ambiguous.add(key)
        else:
            index[key] = (p.id,)
    for key in ambiguous:
        index.pop(key, None)
    return index, packages


def purchased_groups(draft, snapshot):
    army = snapshot.armies[draft.army_id]
    groups = {g.id: [] for g in draft.groups}
    for troop in draft.troopers:
        p = army.profiles.get(troop.profile_id)
        if p is None or troop.group not in groups:
            raise ValueError("Army code requires exact profiles in supported Combat Groups.")
        if p.slots or p.servant or p.puppet or p.cyberplug:
            groups[troop.group].append(p.id)
        # Included ancillary/alternate models are implied by the selected purchase.
    return groups


def controller_for(child, troops, army):
    p = army.profiles[child.profile_id]
    candidates = []
    for troop in troops:
        if troop.group != child.group or troop.id == child.id:
            continue
        q = army.profiles[troop.profile_id]
        if not q.slots or troop.parent_id is not None:
            continue
        if p.puppet and q.unit_id == 1098 and q.group_id == 1:
            candidates.append(troop.id)
        elif p.cyberplug and q.has("Cyberplug"):
            candidates.append(troop.id)
        elif p.servant and (q.has("Doctor") or q.has("Engineer")):
            candidates.append(troop.id)
    if len(candidates) != 1:
        raise ValueError(f"{p.name} needs one unambiguous compatible same-group controller for Army exchange; "
                         "use native JSON when controller assignment is ambiguous.")
    return candidates[0]


def check_draft(draft, snapshot):
    if (draft.snapshot_revision != snapshot.revision or draft.army_id not in snapshot.armies
            or draft.format_id != "standard-300" or draft.ruleset_id not in (None, snapshot.rules.id)):
        raise ValueError("Army exchange requires the active standard-300 roster and rules snapshot.")
    value = analyze(draft, snapshot)
    errors = [issue.message for issue in value.diagnostics if issue.severity == "error"]
    if errors:
        raise ValueError("Resolve roster errors before Army exchange: " + "; ".join(errors))
    return value


def group_records(ids, index, packages):
    remaining = Counter(ids)
    result = []
    ordinary = {members[0]: key for key, members in index.items()
                if key[1] != 0 and len(members) == 1}
    for id_ in ids:
        if not remaining[id_]:
            continue
        matching = [(key, members) for key, members in packages.items()
                    if id_ in members and not (Counter(members) - remaining)]
        if matching:
            # Same-group duplicate components have no independent pair identity.
            # Prefer the earliest available distinct component, then wire key.
            key, members = min(matching, key=lambda pair: (
                min((i for i, member in enumerate(ids) if member != id_ and member in pair[1]),
                    default=len(ids)), pair[0]))
        elif id_ in ordinary:
            key, members = ordinary[id_], (id_,)
        else:
            raise ValueError(f"No complete, unambiguous Army code purchase for {id_}.")
        result.append(key)
        remaining.subtract(members)
    if any(remaining.values()):
        raise ValueError("Army code would omit a purchased profile.")
    return result


def encode_army(draft: ArmyList, snapshot: Snapshot) -> ArmyCodeExport:
    value = check_draft(draft, snapshot)
    army = snapshot.armies[draft.army_id]
    index, packages = wire_index(army)
    groups = purchased_groups(draft, snapshot)
    for troop in draft.troopers:
        p = army.profiles[troop.profile_id]
        if p.servant or p.puppet or p.cyberplug:
            if troop.parent_id != controller_for(troop, draft.troopers, army):
                raise ValueError("Army code cannot preserve the selected paid controller assignment.")
    if sorted(groups) not in ([1], [1, 2]):
        raise ValueError("Army code requires one or two sequential standard Combat Groups.")
    if len(draft.name) > 120:
        raise ValueError("Army code list name exceeds 120 characters.")
    data = bytearray(integer(army.id) + string(army.slug) + string(draft.name))
    data += integer(300) + integer(len(groups))
    for group in sorted(groups):
        records = group_records(groups[group], index, packages)
        data += b"".join(map(integer, (group, 1, 0, len(records))))
        for record in records:
            data += b"\0" + b"".join(map(integer, record)) + b"\0\0"
    code = b64encode(data).decode("ascii")
    # Guard against silent collapse even if a future mapping is introduced.
    restored = decode_army(code, snapshot)
    original = {g: Counter(ids) for g, ids in groups.items()}
    returned = {g: Counter(ids) for g, ids in purchased_groups(restored, snapshot).items()}
    if (original != returned or restored.name != draft.name or restored.army_id != draft.army_id):
        raise ValueError("Army code failed exact roster round-trip validation.")
    after = analyze(restored, snapshot)
    if (value.points, value.swc_spent, value.swc_bonus, value.slots) != (
            after.points, after.swc_spent, after.swc_bonus, after.slots):
        raise ValueError("Army code round trip changed the roster totals.")
    return ArmyCodeExport(code=code, url=OFFICIAL + quote(code, safe=""),
                          warnings=(NOTICE, CANDIDATE), points=value.points,
                          swc_spent=str(value.swc_spent), swc_bonus=str(value.swc_bonus), slots=value.slots)


def decode_army(code: str, snapshot: Snapshot) -> ArmyList:
    data = payload(code)
    army_id = read_integer(data)
    army = snapshot.armies.get(army_id)
    if army is None:
        raise ValueError(f"Army {army_id} is not registered in the active snapshot.")
    if read_string(data) != army.slug:
        raise ValueError("Army code faction ID and slug do not match the pinned roster.")
    name = read_string(data)
    if len(name) > 120 or read_integer(data) != 300:
        raise ValueError("Only standard 300-point Army codes with supported list names are supported.")
    count = read_integer(data)
    if count not in (1, 2):
        raise ValueError("Only one or two standard Combat Groups are supported.")
    index, _ = wire_index(army)
    troops = []
    for group in range(1, count + 1):
        if read_integer(data) != group or read_integer(data) != 1 or read_integer(data) != 0:
            raise ValueError("Unsupported Combat Group layout or Reinforcements section.")
        records = read_integer(data)
        if records > 30:
            raise ValueError("Too many Army code purchase records.")
        for _ in range(records):
            read_integer(data)  # UI slot index is not a local trooper identity.
            key = tuple(read_integer(data) for _ in range(3))
            if read_integer(data) != 0 or read_integer(data) != 0:
                raise ValueError("Spec-Ops or modifier records are not supported.")
            members = index.get(key)
            if members is None:
                raise ValueError(f"Unknown or unsupported Army purchase {army_id}/{key[0]}/{key[1]}/{key[2]}. "
                                 "The exact option may have changed since the pinned roster.")
            for profile in members:
                troops.append(Trooper(id=f"army:{len(troops)+1}", profile_id=profile, group=group))
    if data.read(1):
        raise ValueError("Unexpected trailing Army code data.")
    troops = [t.model_copy(update={"parent_id": controller_for(t, troops, army)})
              if (army.profiles[t.profile_id].servant or army.profiles[t.profile_id].puppet
                   or army.profiles[t.profile_id].cyberplug) else t
              for t in troops]
    draft = new_draft(snapshot, army_id, name=name, include_defaults=False)
    draft = draft.model_copy(update={"groups": tuple(CombatGroup(id=g) for g in range(1, count + 1))})
    result = preview(draft, Edit(expected_revision=0, put_troopers=tuple(troops)), snapshot)
    if not result.accepted:
        raise ValueError("Army code roster failed local validation: " + "; ".join(d.message for d in result.blockers))
    return result.proposed.model_copy(update={"revision": 0})
