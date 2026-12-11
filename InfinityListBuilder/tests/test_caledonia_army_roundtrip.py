"""Reproduce one live Army exchange using the app's existing native list API."""

from base64 import b64decode, b64encode
from io import BytesIO
from urllib.parse import unquote

from fastapi.testclient import TestClient

from backend.api import create_app

ARMY_ID = 302
SLUG = "caledonian-highlander-army"
NAME = "CHA Round Trip"
GROUPS = (
    ("302/259/1/1/2", "302/250/1/1/3", "302/245/1/1/2", "302/245/1/1/2",
     "302/263/1/1/2", "302/251/1/1/2", "302/1570/1/1/3", "302/254/1/1/1"),
    ("302/680/1/1/2338", "302/257/1/2/3", "302/1284/1/1/4761", "302/239/1/1/2",
     "302/239/1/1/2", "302/264/1/1/2", "302/256/1/1/3"),
)
# Captured from the official Generate Army code dialog after loading this roster.
OFFICIAL_CODE = (
    "gS4aY2FsZWRvbmlhbi1oaWdobGFuZGVyLWFybXkOQ0hBIFJvdW5kIFRyaXCBLAIBAQAIAIED"
    "AQIAAACA%2BgEDAAAAgPUBAgAAAID1AQIAAACBBwECAAAAgPsBAgAAAIYiAQMAAACA%2FgEBAAA"
    "CAQAHAIKoAYkiAAAAgQEBAwAAAIUEAZKZAAAAgO8BAgAAAIDvAQIAAACBCAECAAAAgQABAwAA"
)


def encode_integer(value):
    assert 0 <= value < 32768
    if value < 128:
        return bytes((value,))
    return bytes((128 | (value >> 8), value & 255))


def encode_text(value):
    data = value.encode("utf-8")
    return encode_integer(len(data)) + data


def encode_standard_list(draft):
    """Encode the observed main-section-only Army v7.3.0 records for the audit."""
    groups = {group["id"]: [] for group in draft["groups"]}
    for trooper in draft["troopers"]:
        assert trooper["parent_id"] is None
        _, unit, profile_group, _, option = map(int, trooper["profile_id"].split("/"))
        groups[trooper["group"]].append((unit, profile_group, option))
    data = bytearray(encode_integer(draft["army_id"]) + encode_text(SLUG) + encode_text(draft["name"]))
    data += encode_integer(300) + encode_integer(len(groups))
    for group, members in groups.items():
        data += bytes((group, 1, 0, len(members)))
        for member in members:
            data += b"\0" + b"".join(map(encode_integer, member)) + b"\0\0"
    return b64encode(data).decode("ascii")


def read_integer(data):
    first = data.read(1)
    assert first, "Unexpected end of Army code"
    if first[0] < 128:
        return first[0]
    second = data.read(1)
    assert second, "Incomplete Army code integer"
    return ((first[0] & 127) << 8) | second[0]


def decode_standard_list(code, army):
    data = BytesIO(b64decode(unquote(code), validate=True))
    assert read_integer(data) == army.id
    assert data.read(read_integer(data)).decode("utf-8") == army.slug
    name = data.read(read_integer(data)).decode("utf-8")
    assert read_integer(data) == 300
    groups = []
    profiles = {(p.unit_id, p.group_id, p.option_id): p.id for p in army.profiles.values() if p.slots}
    for group in range(1, read_integer(data) + 1):
        assert read_integer(data) == group
        assert data.read(2) == b"\1\0"
        members = []
        for _ in range(read_integer(data)):
            assert data.read(1) == b"\0"
            key = (read_integer(data), read_integer(data), read_integer(data))
            members.append(profiles[key])
            assert data.read(2) == b"\0\0"
        groups.append(tuple(members))
    assert not data.read()
    return name, tuple(groups)


def prepare_list(client, groups, name=NAME, add_fireteam=False):
    created = client.post("/lists", json={"army_id": ARMY_ID, "name": name})
    assert created.status_code == 201
    path = f"/lists/{created.json()['id']}"
    troops = [{"id": f"g{group}-{index}", "group": group, "profile_id": profile}
              for group, members in enumerate(groups, 1) for index, profile in enumerate(members, 1)]
    edit = {"expected_revision": 0, "put_troopers": troops}
    if add_fireteam:
        edit["put_teams"] = [{"id": "volunteers", "family_id": "caledonian", "formation": "haris",
                              "member_ids": ["g1-2", "g1-3", "g1-4"]}]
    result = client.post(path + "/edits", json=edit)
    assert result.status_code == 200, result.text
    complete = client.get(path + "/analysis", params={"complete": True}).json()["analysis"]
    assert complete["status"] == "valid-for-supported-rules"
    assert (complete["points"], complete["swc_spent"], complete["slots"]) == (300, "5.5", 15)
    return client.get(path + "/export").json()


def test_official_army_caledonia_roster_round_trip(snapshot):
    with TestClient(create_app(snapshot, ":memory:")) as client:
        original = prepare_list(client, GROUPS, add_fireteam=True)
        assert encode_standard_list(original["draft"]) == unquote(OFFICIAL_CODE)
        name, returned_groups = decode_standard_list(OFFICIAL_CODE, snapshot.armies[ARMY_ID])
        assert (name, returned_groups) == (NAME, GROUPS)
        reconstructed = prepare_list(client, returned_groups, name=name)
        imported = client.post("/lists/import", json=reconstructed)
        assert imported.status_code == 201, imported.text
        imported_draft = imported.json()["draft"]
        assert [(trooper["group"], trooper["profile_id"]) for trooper in imported_draft["troopers"]] == [
            (trooper["group"], trooper["profile_id"]) for trooper in original["draft"]["troopers"]
        ]
        assert imported_draft["name"] == original["draft"]["name"]
        assert imported_draft["army_id"] == ARMY_ID
        assert imported_draft["groups"] == original["draft"]["groups"]
        assert (imported.json()["analysis"]["points"], imported.json()["analysis"]["swc_spent"],
                imported.json()["analysis"]["slots"]) == (300, "5.5", 15)
        assert original["draft"]["teams"] and not imported_draft["teams"]
