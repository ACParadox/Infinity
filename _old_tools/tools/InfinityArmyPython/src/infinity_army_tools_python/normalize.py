from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from .measurements import movement_centimeters_to_inches
from .models import Target
from .parquet_io import TABLE_COLUMNS, records_to_dataframe

METADATA_ITEM_KEYS = (
    "ammunitions",
    "weapons",
    "skills",
    "equips",
    "hack",
    "martialArts",
    "metachemistry",
    "booty",
)

ITEM_ARRAYS = {
    "weapons": "weapon",
    "skills": "skill",
    "equip": "equip",
    "chars": "char",
    "includes": "include",
    "peripheral": "peripheral",
}


@dataclass
class NormalizedUnitTables:
    units: list[dict[str, Any]] = field(default_factory=list)
    profile_groups: list[dict[str, Any]] = field(default_factory=list)
    profiles: list[dict[str, Any]] = field(default_factory=list)
    options: list[dict[str, Any]] = field(default_factory=list)
    profile_items: list[dict[str, Any]] = field(default_factory=list)
    option_items: list[dict[str, Any]] = field(default_factory=list)
    orders: list[dict[str, Any]] = field(default_factory=list)
    unit_filter_items: list[dict[str, Any]] = field(default_factory=list)

    def extend(self, other: NormalizedUnitTables) -> None:
        self.units.extend(other.units)
        self.profile_groups.extend(other.profile_groups)
        self.profiles.extend(other.profiles)
        self.options.extend(other.options)
        self.profile_items.extend(other.profile_items)
        self.option_items.extend(other.option_items)
        self.orders.extend(other.orders)
        self.unit_filter_items.extend(other.unit_filter_items)


def as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def compact_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), default=str)


def _to_int(value: Any) -> int | None:
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _as_mapping(value: Any) -> Mapping[str, Any]:
    return value if isinstance(value, Mapping) else {}


def normalize_factions(metadata: Mapping[str, Any], *, game: str = "N5") -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for item in as_list(metadata.get("factions")):
        if not isinstance(item, Mapping):
            continue
        faction_id = _to_int(item.get("id"))
        parent_id = _to_int(item.get("parent"))
        records.append(
            {
                "game": game,
                "faction_id": faction_id,
                "parent_id": parent_id,
                "name": item.get("name"),
                "slug": item.get("slug"),
                "discontinued": item.get("discontinued")
                if isinstance(item.get("discontinued"), bool)
                else None,
                "logo": item.get("logo"),
                "is_vanilla": faction_id is not None and faction_id == parent_id,
            }
        )
    return records


def normalize_metadata_items(metadata: Mapping[str, Any], *, game: str = "N5") -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for key in METADATA_ITEM_KEYS:
        for item in as_list(metadata.get(key)):
            if isinstance(item, Mapping):
                records.append(
                    {
                        "game": game,
                        "item_kind": key,
                        "item_id": _to_int(item.get("id")),
                        "name": item.get("name"),
                        "abbr": item.get("abbr"),
                        "payload_json": compact_json(item),
                    }
                )
            else:
                records.append(
                    {
                        "game": game,
                        "item_kind": key,
                        "item_id": None,
                        "name": None,
                        "abbr": None,
                        "payload_json": compact_json(item),
                    }
                )
    return records


def _common_lineage(
    *,
    game: str,
    target: Target,
    source_file: str,
) -> dict[str, Any]:
    return {
        "game": game,
        "target_id": target.id,
        "target_name": target.name,
        "source_file": source_file,
    }


def _item_record(
    item: Any,
    *,
    base: Mapping[str, Any],
    item_kind: str,
) -> dict[str, Any]:
    if isinstance(item, Mapping):
        extra = item.get("extra")
        return {
            **base,
            "item_kind": item_kind,
            "item_id": _to_int(item.get("id")),
            "item_order": _to_int(item.get("order")),
            "quantity": _to_int(item.get("q")),
            "extra_json": compact_json(extra) if extra is not None else None,
            "payload_json": compact_json(item),
        }
    return {
        **base,
        "item_kind": item_kind,
        "item_id": _to_int(item),
        "item_order": None,
        "quantity": None,
        "extra_json": None,
        "payload_json": compact_json(item),
    }


def _profile_item_records(
    profile: Mapping[str, Any],
    *,
    game: str,
    target_id: int,
    unit_id: int | None,
    profile_group_id: int | None,
    profile_id: int | None,
    source_file: str,
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    base = {
        "game": game,
        "target_id": target_id,
        "unit_id": unit_id,
        "profile_group_id": profile_group_id,
        "profile_id": profile_id,
        "source_file": source_file,
    }
    for array_key, item_kind in ITEM_ARRAYS.items():
        for item in as_list(profile.get(array_key)):
            records.append(_item_record(item, base=base, item_kind=item_kind))
    return records


def _option_item_records(
    option: Mapping[str, Any],
    *,
    game: str,
    target_id: int,
    unit_id: int | None,
    profile_group_id: int | None,
    option_scope: str,
    option_id: int | None,
    source_file: str,
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    base = {
        "game": game,
        "target_id": target_id,
        "unit_id": unit_id,
        "profile_group_id": profile_group_id,
        "option_scope": option_scope,
        "option_id": option_id,
        "source_file": source_file,
    }
    for array_key, item_kind in ITEM_ARRAYS.items():
        for item in as_list(option.get(array_key)):
            records.append(_item_record(item, base=base, item_kind=item_kind))
    return records


def _order_records(
    option: Mapping[str, Any],
    *,
    game: str,
    target_id: int,
    unit_id: int | None,
    profile_group_id: int | None,
    option_scope: str,
    option_id: int | None,
    source_file: str,
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for order in as_list(option.get("orders")):
        order_map = _as_mapping(order)
        records.append(
            {
                "game": game,
                "target_id": target_id,
                "unit_id": unit_id,
                "profile_group_id": profile_group_id,
                "option_scope": option_scope,
                "option_id": option_id,
                "order_type": order_map.get("type"),
                "list_value": _to_int(order_map.get("list")),
                "total": _to_int(order_map.get("total")),
                "payload_json": compact_json(order),
                "source_file": source_file,
            }
        )
    return records


def _normalize_option(
    option: Mapping[str, Any],
    *,
    tables: NormalizedUnitTables,
    game: str,
    target_id: int,
    unit_id: int | None,
    profile_group_id: int | None,
    option_scope: str,
    source_file: str,
) -> None:
    option_id = _to_int(option.get("id"))
    tables.options.append(
        {
            "game": game,
            "target_id": target_id,
            "unit_id": unit_id,
            "profile_group_id": profile_group_id,
            "option_scope": option_scope,
            "option_id": option_id,
            "name": option.get("name"),
            "points": _to_int(option.get("points")),
            "swc": option.get("swc"),
            "minis": _to_int(option.get("minis")),
            "disabled": option.get("disabled") if isinstance(option.get("disabled"), bool) else None,
            "source_file": source_file,
        }
    )
    tables.option_items.extend(
        _option_item_records(
            option,
            game=game,
            target_id=target_id,
            unit_id=unit_id,
            profile_group_id=profile_group_id,
            option_scope=option_scope,
            option_id=option_id,
            source_file=source_file,
        )
    )
    tables.orders.extend(
        _order_records(
            option,
            game=game,
            target_id=target_id,
            unit_id=unit_id,
            profile_group_id=profile_group_id,
            option_scope=option_scope,
            option_id=option_id,
            source_file=source_file,
        )
    )


def normalize_units(
    target: Target,
    payload: Mapping[str, Any],
    *,
    game: str = "N5",
    source_file: str | None = None,
) -> NormalizedUnitTables:
    tables = NormalizedUnitTables()
    source_file = source_file or f"{target.id}.json"
    api_version = payload.get("version")
    lineage = _common_lineage(game=game, target=target, source_file=source_file)

    for unit in as_list(payload.get("units")):
        if not isinstance(unit, Mapping):
            continue
        faction_ids = {_to_int(value) for value in as_list(unit.get("factions"))}
        faction_ids.discard(None)
        if target.id not in faction_ids:
            continue
        unit_id = _to_int(unit.get("id"))
        tables.units.append(
            {
                **lineage,
                "api_version": api_version,
                "unit_id": unit_id,
                "id_army": _to_int(unit.get("idArmy")),
                "canonical": _to_int(unit.get("canonical")),
                "isc": unit.get("isc"),
                "isc_abbr": unit.get("iscAbbr"),
                "name": unit.get("name"),
                "slug": unit.get("slug"),
                "notes": unit.get("notes"),
                "unit_factions_json": compact_json(as_list(unit.get("factions"))),
            }
        )

        for option in as_list(unit.get("options")):
            if isinstance(option, Mapping):
                _normalize_option(
                    option,
                    tables=tables,
                    game=game,
                    target_id=target.id,
                    unit_id=unit_id,
                    profile_group_id=None,
                    option_scope="unit",
                    source_file=source_file,
                )

        filters = unit.get("filters")
        if isinstance(filters, Mapping):
            for filter_kind, values in filters.items():
                for value in as_list(values):
                    filter_id = _to_int(value.get("id")) if isinstance(value, Mapping) else _to_int(value)
                    tables.unit_filter_items.append(
                        {
                            "game": game,
                            "target_id": target.id,
                            "unit_id": unit_id,
                            "filter_kind": filter_kind,
                            "filter_id": filter_id,
                            "payload_json": compact_json(value),
                            "source_file": source_file,
                        }
                    )

        for group in as_list(unit.get("profileGroups")):
            if not isinstance(group, Mapping):
                continue
            group_id = _to_int(group.get("id"))
            tables.profile_groups.append(
                {
                    "game": game,
                    "target_id": target.id,
                    "unit_id": unit_id,
                    "profile_group_id": group_id,
                    "category_id": _to_int(group.get("category")),
                    "isc": group.get("isc"),
                    "notes": group.get("notes"),
                    "source_file": source_file,
                }
            )
            for profile in as_list(group.get("profiles")):
                if not isinstance(profile, Mapping):
                    continue
                move = as_list(profile.get("move"))
                profile_id = _to_int(profile.get("id"))
                raw_move_first = _to_int(move[0]) if len(move) > 0 else None
                raw_move_second = _to_int(move[1]) if len(move) > 1 else None
                tables.profiles.append(
                    {
                        "game": game,
                        "target_id": target.id,
                        "unit_id": unit_id,
                        "profile_group_id": group_id,
                        "profile_id": profile_id,
                        "name": profile.get("name"),
                        "move_first": movement_centimeters_to_inches(raw_move_first),
                        "move_second": movement_centimeters_to_inches(raw_move_second),
                        "cc": _to_int(profile.get("cc")),
                        "bs": _to_int(profile.get("bs")),
                        "ph": _to_int(profile.get("ph")),
                        "wip": _to_int(profile.get("wip")),
                        "arm": _to_int(profile.get("arm")),
                        "bts": _to_int(profile.get("bts")),
                        "w": _to_int(profile.get("w")),
                        "s": _to_int(profile.get("s")),
                        "ava": _to_int(profile.get("ava")),
                        "type_id": _to_int(profile.get("type")),
                        "is_structure": profile.get("str") if isinstance(profile.get("str"), bool) else None,
                        "logo": profile.get("logo"),
                        "notes": profile.get("notes"),
                        "source_file": source_file,
                    }
                )
                tables.profile_items.extend(
                    _profile_item_records(
                        profile,
                        game=game,
                        target_id=target.id,
                        unit_id=unit_id,
                        profile_group_id=group_id,
                        profile_id=profile_id,
                        source_file=source_file,
                    )
                )

            for option in as_list(group.get("options")):
                if isinstance(option, Mapping):
                    _normalize_option(
                        option,
                        tables=tables,
                        game=game,
                        target_id=target.id,
                        unit_id=unit_id,
                        profile_group_id=group_id,
                        option_scope="profile_group",
                        source_file=source_file,
                    )

    return tables


def normalize_all(
    metadata: Mapping[str, Any],
    unit_payloads: Mapping[int, Mapping[str, Any]],
    targets: Sequence[Target],
    *,
    game: str = "N5",
) -> dict[str, Any]:
    target_by_id = {target.id: target for target in targets}
    all_unit_tables = NormalizedUnitTables()
    for target_id, payload in sorted(unit_payloads.items()):
        target = target_by_id.get(target_id) or Target(
            id=target_id,
            name=str(target_id),
            parent_id=None,
            source="manual",
        )
        all_unit_tables.extend(
            normalize_units(target, payload, game=game, source_file=f"{target_id}.json")
        )

    records_by_table: dict[str, list[dict[str, Any]]] = {
        "factions": normalize_factions(metadata, game=game),
        "metadata_items": normalize_metadata_items(metadata, game=game),
        "units": all_unit_tables.units,
        "profile_groups": all_unit_tables.profile_groups,
        "profiles": all_unit_tables.profiles,
        "options": all_unit_tables.options,
        "profile_items": all_unit_tables.profile_items,
        "option_items": all_unit_tables.option_items,
        "orders": all_unit_tables.orders,
        "unit_filter_items": all_unit_tables.unit_filter_items,
    }

    return {
        table_name: records_to_dataframe(records, TABLE_COLUMNS[table_name])
        for table_name, records in records_by_table.items()
    }
