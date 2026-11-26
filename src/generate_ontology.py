from collections import defaultdict
from pathlib import Path
import re
import rdflib
import requests
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, SKOS, XSD

from constants import *

import hashlib
import json
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

CACHE_DIR = Path(".api_cache")


def create_session() -> requests.Session:
    session = requests.Session()
    session.headers.update({"User-Agent": "DeadlockOntologyBuilder/1.0"})
    retry = Retry(
        total=4,
        backoff_factor=5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


SESSION = create_session()


def fetch_json(url: str, use_cache: bool = True):
    CACHE_DIR.mkdir(exist_ok=True)
    cache_key = hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]
    cache_file = CACHE_DIR / f"{cache_key}.json"

    if use_cache and cache_file.exists():
        print(f"Loading cached: {url}")
        return json.loads(cache_file.read_text(encoding="utf-8"))

    print(f"Fetching: {url}")
    response = SESSION.get(url, timeout=(15, 180))
    response.raise_for_status()
    data = response.json()

    if use_cache:
        cache_file.write_text(json.dumps(data), encoding="utf-8")
    return data

API_ENDPOINTS = {
    "heroes": "https://api.deadlock-api.com/v1/assets/heroes",
    "abilities": "https://api.deadlock-api.com/v1/assets/items/by-type/ability",
    "items": "https://api.deadlock-api.com/v1/assets/items/by-type/upgrade",
    "hero_matchups": "https://api.deadlock-api.com/v1/analytics/hero-counter-stats",
    "hero_synergies": "https://api.deadlock-api.com/v1/analytics/hero-synergy-stats",
    "lane_matchups": "https://api.deadlock-api.com/v1/analytics/lane-matchup-stats",
    "team_comps": "https://api.deadlock-api.com/v1/analytics/hero-comb-stats",
}

g = Graph()
DL = Namespace("http://deadlock-guide.org/deadlock#")
g.bind("dl", DL)
g.bind("owl", OWL)
g.bind("rdfs", RDFS)
g.bind("skos", SKOS)

XSD_MAP = {
    "xsd:string": XSD.string,
    "xsd:integer": XSD.integer,
    "xsd:float": XSD.float,
    "xsd:boolean": XSD.boolean,
}

SLOT_TO_CATEGORY = {slot.lower(): category for category, slot in ITEM_CATEGORIES.items()}
SLOT_TO_CATEGORY.update({category.lower(): category for category in ITEM_CATEGORIES})


def camel_case_split(identifier: str) -> str:
    pattern = r".+?(?:(?<=[a-z])(?=[A-Z0-9])|(?<=[A-Z])(?=[A-Z][a-z])|(?<=[0-9])(?=[A-Za-z])|$)"
    return " ".join(m.group(0) for m in re.finditer(pattern, identifier))


def make_uri(name: str):
    parts = re.findall(r"[a-zA-Z0-9]+", str(name))
    clean = "".join(part[0].upper() + part[1:] for part in parts if part)
    return DL[clean]


def strip_html(text: str) -> str:
    return re.sub(r"<[^>]+>", " ", text)


def normalize_search_text(text: str) -> str:
    cleaned = strip_html(text)
    cleaned = cleaned.replace("_", " ")
    cleaned = camel_case_split(cleaned)
    return re.sub(r"\s+", " ", cleaned).strip().lower()


def build_keyword_lookup(mechanic_keywords: dict[str, list[str]]) -> dict[str, set[str]]:
    lookup = defaultdict(set)
    for mechanic, terms in mechanic_keywords.items():
        for term in terms:
            lookup[term.strip().lower()].add(mechanic)
    return dict(lookup)


STAT_LOOKUP = build_keyword_lookup(STAT_KEYWORDS)
STATUS_EFFECT_LOOKUP = build_keyword_lookup(STATUS_EFFECT_KEYWORDS)


def add_name_and_aliases(uri, display_name: str, extra_aliases: list[str] | None = None):
    g.add((uri, DL.name, Literal(display_name, datatype=XSD.string)))

    aliases = set(extra_aliases or [])
    if "&" in display_name:
        aliases.add(display_name.replace("&", "and"))
    if display_name.lower().startswith("the "):
        aliases.add(display_name[4:].strip())

    compact = display_name.replace(" ", "")
    if compact != display_name and compact.isalnum():
        aliases.add(compact)

    aliases.discard(display_name)
    for alias in sorted(aliases):
        if alias:
            g.add((uri, SKOS.altLabel, Literal(alias, datatype=XSD.string)))


# ---------------------------------------------------------------------------
# TBox & Static Reference Data
# ---------------------------------------------------------------------------


def generate_tbox():
    for cls in CLASS_NAMES:
        g.add((DL[cls], RDF.type, OWL.Class))

    for prop_name, meta in PROPERTY_METADATA.items():
        prop_uri = DL[prop_name]
        prop_type = OWL.ObjectProperty if meta["type"] == "ObjectProperty" else OWL.DatatypeProperty
        g.add((prop_uri, RDF.type, prop_type))

        if "domain" in meta:
            g.add((prop_uri, RDFS.domain, DL[meta["domain"]]))

        if "range" in meta:
            range_val = meta["range"]
            range_uri = XSD_MAP[range_val] if range_val in XSD_MAP else DL[range_val]
            g.add((prop_uri, RDFS.range, range_uri))

        if "inverse" in meta:
            g.add((prop_uri, OWL.inverseOf, DL[meta["inverse"]]))


def ensure_stage_node(stage_name: str, cache: set[str]):
    stage_uri = make_uri(stage_name)
    if stage_name in cache:
        return stage_uri
    cache.add(stage_name)

    g.add((stage_uri, RDF.type, DL.GameStage))
    add_name_and_aliases(stage_uri, camel_case_split(stage_name), [stage_name])

    stage_info = GAME_STAGES.get(stage_name)
    if stage_info:
        g.add((stage_uri, DL.stageBeginTime, Literal(stage_info["stageBeginTime"], datatype=XSD.integer)))
        g.add((stage_uri, DL.stageEndTime, Literal(stage_info["stageEndTime"], datatype=XSD.integer)))
    return stage_uri


def ensure_situation_node(situation_name: str, cache: set[str]):
    situation_uri = make_uri(situation_name)
    if situation_name in cache:
        return situation_uri
    cache.add(situation_name)

    g.add((situation_uri, RDF.type, DL.Situation))
    add_name_and_aliases(situation_uri, camel_case_split(situation_name), [situation_name])
    return situation_uri


def ensure_map_entity_node(entity_name: str, cache: set[str]):
    entity_uri = make_uri(entity_name)
    if entity_name in cache:
        return entity_uri
    cache.add(entity_name)

    g.add((entity_uri, RDF.type, DL.MapEntity))
    aliases = [entity_name] + MAP_ENTITIES.get(entity_name, [])
    add_name_and_aliases(entity_uri, camel_case_split(entity_name), aliases)
    return entity_uri


def ensure_role_node(role_name: str, role_cache: set[str], stage_cache: set[str]):
    role_uri = make_uri(role_name)
    if role_name in role_cache:
        return role_uri
    role_cache.add(role_name)

    g.add((role_uri, RDF.type, DL.Role))
    g.add((role_uri, DL.name, Literal(role_name, datatype=XSD.string)))

    meta = ROLE_METADATA.get(role_name, {})
    for target_role in meta.get("strongAgainstRole", []):
        target_uri = ensure_role_node(target_role, role_cache, stage_cache)
        g.add((role_uri, DL.strongAgainstRole, target_uri))
        g.add((target_uri, DL.weakAgainstRole, role_uri))

    for weak_role in meta.get("weakAgainstRole", []):
        weak_uri = ensure_role_node(weak_role, role_cache, stage_cache)
        g.add((role_uri, DL.weakAgainstRole, weak_uri))
        g.add((weak_uri, DL.strongAgainstRole, role_uri))

    for stage in meta.get("strongInStage", []):
        stage_uri = ensure_stage_node(stage, stage_cache)
        g.add((role_uri, DL.strongInStage, stage_uri))

    return role_uri


def populate_static_entities():
    stage_cache: set[str] = set()
    situation_cache: set[str] = set()
    entity_cache: set[str] = set()
    role_cache: set[str] = set()

    for stage_name in GAME_STAGES:
        ensure_stage_node(stage_name, stage_cache)

    for sit_name in SITUATIONS:
        ensure_situation_node(sit_name, situation_cache)

    for entity_name in MAP_ENTITIES:
        ensure_map_entity_node(entity_name, entity_cache)

    for role_name in ROLE_METADATA:
        ensure_role_node(role_name, role_cache, stage_cache)

    for strategy_name, info in STRATEGY_METADATA.items():
        strategy_uri = make_uri(strategy_name)
        g.add((strategy_uri, RDF.type, DL.Strategy))
        add_name_and_aliases(strategy_uri, camel_case_split(strategy_name), [strategy_name])

        for role_name in info.get("recommendedRole", []):
            g.add((strategy_uri, DL.recommendedRole, ensure_role_node(role_name, role_cache, stage_cache)))
        for stage_name in info.get("recommendedStage", []):
            g.add((strategy_uri, DL.recommendedStage, ensure_stage_node(stage_name, stage_cache)))
        for sit_name in info.get("applicableInSituation", []):
            g.add((strategy_uri, DL.applicableInSituation, ensure_situation_node(sit_name, situation_cache)))
        for entity_name in info.get("targetsEntity", []):
            g.add((strategy_uri, DL.targetsEntity, ensure_map_entity_node(entity_name, entity_cache)))

    for stat_name, alt_labels in STATS.items():
        stat_uri = make_uri(stat_name)
        g.add((stat_uri, RDF.type, DL.Stat))
        aliases = [stat_name] + alt_labels + [camel_case_split(a) for a in alt_labels]
        add_name_and_aliases(stat_uri, camel_case_split(stat_name), aliases)

    for effect_name in STATUS_EFFECTS:
        effect_uri = make_uri(effect_name)
        g.add((effect_uri, RDF.type, DL.StatusEffect))
        add_name_and_aliases(effect_uri, camel_case_split(effect_name), [effect_name])

        meta = STATUS_EFFECT_METADATA.get(effect_name, {})
        g.add((effect_uri, DL.isBuff, Literal(meta.get("isBuff", True), datatype=XSD.boolean)))
        g.add((effect_uri, DL.description, Literal(meta.get("description", ""), datatype=XSD.string)))

    return stage_cache, role_cache


# ---------------------------------------------------------------------------
# Mechanic & Counter Extraction (Stats & Status Effects)
# ---------------------------------------------------------------------------


def collect_searchable_text(asset: dict) -> str:
    chunks = []

    desc = asset.get("description")
    if isinstance(desc, str):
        chunks.append(desc)
    elif isinstance(desc, dict):
        for key in ("desc", "active", "passive"):
            val = desc.get(key)
            if isinstance(val, str):
                chunks.append(val)

    props = asset.get("properties")
    if isinstance(props, dict):
        for prop_key, prop_val in props.items():
            chunks.append(prop_key)
            if isinstance(prop_val, dict):
                label = prop_val.get("label")
                if isinstance(label, str):
                    chunks.append(label)

    return normalize_search_text(" ".join(chunks))


def link_mechanics_and_counters(entity_uri, asset: dict):
    text = collect_searchable_text(asset)
    if not text:
        return

    used_stats: set[str] = set()
    used_effects: set[str] = set()

    for term, matched_stats in STAT_LOOKUP.items():
        if re.search(rf"\b{re.escape(term)}\b", text):
            used_stats.update(matched_stats)

    for term, matched_effects in STATUS_EFFECT_LOOKUP.items():
        if re.search(rf"\b{re.escape(term)}\b", text):
            used_effects.update(matched_effects)

    # Avoid matching plain "silence" solely from "movement silence"
    if "MovementSilence" in used_effects and "Silence" in used_effects:
        cleaned = re.sub(r"\bmovement silence\b", "", text)
        if not re.search(r"\bsilence[sd]?\b", cleaned):
            used_effects.discard("Silence")

    countered_stats: set[str] = set()
    countered_effects: set[str] = set()

    for mechanic in used_stats | used_effects:
        counter_info = COUNTERS.get(mechanic, {})
        countered_stats.update(counter_info.get("stats", []))
        countered_effects.update(counter_info.get("status_effects", []))

    for stat_name in sorted(used_stats):
        g.add((entity_uri, DL.usesStat, make_uri(stat_name)))

    for effect_name in sorted(used_effects):
        g.add((entity_uri, DL.usesStatusEffect, make_uri(effect_name)))

    for stat_name in sorted(countered_stats):
        g.add((entity_uri, DL.countersStat, make_uri(stat_name)))

    for effect_name in sorted(countered_effects):
        g.add((entity_uri, DL.countersStatusEffect, make_uri(effect_name)))


# ---------------------------------------------------------------------------
# Items, Abilities & Heroes
# ---------------------------------------------------------------------------


def is_valid_item(item: dict) -> bool:
    if not isinstance(item, dict) or not item.get("name"):
        return False
    if item.get("disabled", False) or item.get("shopable") is False:
        return False
    if item.get("is_street_brawl", False) or "street_brawl" in item.get("class_name", "").lower():
        return False
    slot_type = (item.get("item_slot_type") or "").lower()
    return slot_type in SLOT_TO_CATEGORY and item.get("item_tier") is not None


def populate_items(raw_items: list[dict], stage_cache: set[str]):
    valid_items = [item for item in raw_items if is_valid_item(item)]
    items_by_id: dict[int, object] = {}
    items_by_class: dict[str, object] = {}

    for item in valid_items:
        item_name = item["name"].strip()
        class_name = item.get("class_name", "")
        item_uri = make_uri(class_name or item_name)

        if item.get("id") is not None:
            items_by_id[int(item["id"])] = item_uri
        if class_name:
            items_by_class[class_name] = item_uri

        g.add((item_uri, RDF.type, DL.Item))
        add_name_and_aliases(item_uri, item_name)

        slot_type = (item.get("item_slot_type") or "").lower()
        category = SLOT_TO_CATEGORY.get(slot_type)
        if category:
            g.add((item_uri, DL.category, Literal(category, datatype=XSD.string)))

        tier = item.get("item_tier")
        if tier is not None:
            g.add((item_uri, DL.tier, Literal(int(tier), datatype=XSD.integer)))
            for stage_name in TIER_TO_STAGES.get(int(tier), []):
                g.add((item_uri, DL.recommendedStage, ensure_stage_node(stage_name, stage_cache)))

        cost = item.get("cost")
        if cost is not None:
            g.add((item_uri, DL.price, Literal(int(cost), datatype=XSD.integer)))

        link_mechanics_and_counters(item_uri, item)

    # Link upgrade components (buildsFrom / buildsTo)
    for item in valid_items:
        class_name = item.get("class_name", "")
        item_uri = items_by_class.get(class_name) or make_uri(item["name"])
        for comp_ref in item.get("component_items") or []:
            comp_uri = (
                items_by_id.get(comp_ref)
                if isinstance(comp_ref, int)
                else items_by_class.get(str(comp_ref))
            )
            if comp_uri:
                g.add((item_uri, DL.buildsFrom, comp_uri))
                g.add((comp_uri, DL.buildsTo, item_uri))

    return items_by_id, items_by_class


def is_generic_hero(hero: dict) -> bool:
    if not isinstance(hero, dict) or not hero.get("name"):
        return True
    if hero.get("disabled", False) or hero.get("in_development", False):
        return True
    if hero.get("player_selectable") is False:
        return True

    name = hero["name"].strip()
    class_name = hero.get("class_name", "")
    if name in EXCLUDED_HEROES or class_name in EXCLUDED_HEROES:
        return True

    combined = f"{name} {class_name}".lower()
    return any(sub in combined for sub in EXCLUDED_HERO_SUBSTRINGS)


def is_generic_ability(ability: dict, slot: str | None = None) -> bool:
    if not isinstance(ability, dict) or not ability.get("name"):
        return True
    if ability.get("disabled", False):
        return True

    if slot and slot.lower() not in VALID_ABILITY_SLOTS:
        return True

    ability_type = (ability.get("ability_type") or "").lower()
    if ability_type and ability_type not in VALID_ABILITY_TYPES:
        return True

    combined = f"{ability['name']} {ability.get('class_name', '')}".lower()
    return any(kw in combined for kw in EXCLUDED_ABILITY_KEYWORDS)


def extract_popular_item_refs(raw_popular) -> list:
    refs = []
    if isinstance(raw_popular, (int, str)):
        refs.append(raw_popular)
    elif isinstance(raw_popular, list):
        for entry in raw_popular:
            refs.extend(extract_popular_item_refs(entry))
    elif isinstance(raw_popular, dict):
        for key in ("item_id", "id", "class_name", "item_class_name"):
            if key in raw_popular and isinstance(raw_popular[key], (int, str)):
                refs.append(raw_popular[key])
                return refs
        for val in raw_popular.values():
            refs.extend(extract_popular_item_refs(val))
    return refs


def populate_heroes_and_abilities(
    raw_heroes: list[dict],
    raw_abilities: list[dict],
    items_by_id: dict[int, object],
    items_by_class: dict[str, object],
    role_cache: set[str],
    stage_cache: set[str],
):
    abilities_by_class = {
        ab["class_name"]: ab
        for ab in raw_abilities
        if isinstance(ab, dict) and ab.get("class_name")
    }
    abilities_by_id = {
        int(ab["id"]): ab
        for ab in raw_abilities
        if isinstance(ab, dict) and ab.get("id") is not None
    }

    heroes_by_id: dict[int, object] = {}
    created_abilities: set[str] = set()

    for hero in raw_heroes:
        if is_generic_hero(hero):
            continue

        hero_name = hero["name"].strip()
        hero_uri = make_uri(hero_name)
        if hero.get("id") is not None:
            heroes_by_id[int(hero["id"])] = hero_uri

        g.add((hero_uri, RDF.type, DL.Hero))
        add_name_and_aliases(hero_uri, hero_name)

        # Rule 10: hero_type -> dl:hasRole
        hero_type = hero.get("hero_type")
        if isinstance(hero_type, str) and hero_type.strip():
            role_name = hero_type.strip().capitalize()
            role_uri = ensure_role_node(role_name, role_cache, stage_cache)
            g.add((hero_uri, DL.hasRole, role_uri))

        # Rule 11: playstyle -> dl:playstyle
        desc = hero.get("description") if isinstance(hero.get("description"), dict) else {}
        playstyle = hero.get("playstyle") or desc.get("playstyle")
        if isinstance(playstyle, str) and playstyle.strip():
            g.add((hero_uri, DL.playstyle, Literal(strip_html(playstyle).strip(), datatype=XSD.string)))

        # Hero signature/ultimate abilities -> dl:hasAbility
        hero_items = hero.get("items") or {}
        if isinstance(hero_items, dict):
            for slot, ab_ref in hero_items.items():
                if slot.lower() not in VALID_ABILITY_SLOTS:
                    continue
                ability = (
                    abilities_by_id.get(ab_ref)
                    if isinstance(ab_ref, int)
                    else abilities_by_class.get(str(ab_ref))
                )
                if not ability or is_generic_ability(ability, slot):
                    continue

                ab_name = ability["name"].strip()
                ab_uri = make_uri(ability.get("class_name") or ab_name)
                if str(ab_uri) not in created_abilities:
                    created_abilities.add(str(ab_uri))
                    g.add((ab_uri, RDF.type, DL.Ability))
                    add_name_and_aliases(ab_uri, ab_name)
                    link_mechanics_and_counters(ab_uri, ability)

                g.add((hero_uri, DL.hasAbility, ab_uri))

        # Rule 12: popular items -> dl:favoredItem
        popular_raw = hero.get("popular_items") or hero.get("popular items") or []
        for item_ref in extract_popular_item_refs(popular_raw):
            item_uri = (
                items_by_id.get(item_ref)
                if isinstance(item_ref, int)
                else items_by_class.get(str(item_ref))
            )
            if item_uri:
                g.add((hero_uri, DL.favoredItem, item_uri))

    return heroes_by_id


# ---------------------------------------------------------------------------
# Analytics: Matchups, Synergies & Team Compositions
# ---------------------------------------------------------------------------


def classify_matchup(winrate: float) -> str:
    if winrate >= 0.51:
        return "Good"
    if winrate >= 0.49:
        return "Even"
    return "Bad"


def classify_synergy(winrate: float) -> str:
    if winrate >= 0.51:
        return "Good"
    return "Even"


def classify_team_comp(winrate: float) -> str:
    """Classify winrate per Rule 9 (<46% Bad, 47%-50% Even, >=51% Good)."""
    pct = round(winrate * 100)
    if pct <= 46:
        return "Bad"
    if pct <= 50:
        return "Even"
    return "Good"


def get_winrate(row: dict) -> float | None:
    matches = row.get("matches_played") or row.get("matches") or 0
    wins = row.get("wins") or 0
    if not matches:
        return None
    return float(wins) / float(matches)


def populate_matchups(rows: list[dict], cls_uri, prefix: str, heroes_by_id: dict[int, object]):
    seen_pairs: set[tuple[int, int]] = set()
    idx = 0

    for row in rows:
        h1_id = row.get("hero_id")
        h2_id = row.get("enemy_hero_id")
        if h1_id is None or h2_id is None:
            continue

        pair = (min(int(h1_id), int(h2_id)), max(int(h1_id), int(h2_id)))
        if pair in seen_pairs:
            continue

        h1_uri = heroes_by_id.get(int(h1_id))
        h2_uri = heroes_by_id.get(int(h2_id))
        winrate = get_winrate(row)
        if not h1_uri or not h2_uri or winrate is None:
            continue

        seen_pairs.add(pair)
        quality = classify_matchup(winrate)
        adv_uri, disadv_uri = (h1_uri, h2_uri)

        idx += 1
        node_uri = DL[f"{prefix}_{idx}"]
        g.add((node_uri, RDF.type, cls_uri))
        g.add((node_uri, DL.atAdvantage, adv_uri))
        g.add((node_uri, DL.atDisadvantage, disadv_uri))
        g.add((node_uri, DL.matchupQuality, Literal(quality, datatype=XSD.string)))


def populate_synergies(rows: list[dict], heroes_by_id: dict[int, object]):
    seen_pairs: set[tuple[int, int]] = set()
    idx = 0

    for row in rows:
        h1_id = row.get("hero_id1") if "hero_id1" in row else row.get("hero_id")
        h2_id = row.get("hero_id2") if "hero_id2" in row else row.get("ally_hero_id")
        if h1_id is None or h2_id is None:
            continue

        pair = (min(int(h1_id), int(h2_id)), max(int(h1_id), int(h2_id)))
        if pair in seen_pairs:
            continue

        h1_uri = heroes_by_id.get(int(h1_id))
        h2_uri = heroes_by_id.get(int(h2_id))
        winrate = get_winrate(row)
        if not h1_uri or not h2_uri or winrate is None:
            continue

        seen_pairs.add(pair)
        idx += 1
        node_uri = DL[f"Synergy_{idx}"]
        g.add((node_uri, RDF.type, DL.Synergy))
        g.add((node_uri, DL.hasHero, h1_uri))
        g.add((node_uri, DL.hasHero, h2_uri))
        g.add((node_uri, DL.synergyQuality, Literal(classify_synergy(winrate), datatype=XSD.string)))


def populate_team_comps(rows: list[dict], heroes_by_id: dict[int, object]):
    idx = 0

    for row in rows:
        hero_ids = row.get("hero_ids") or []
        winrate = get_winrate(row)
        if not hero_ids or winrate is None:
            continue

        hero_uris = [heroes_by_id.get(int(hid)) for hid in hero_ids]
        if any(uri is None for uri in hero_uris):
            continue

        idx += 1
        node_uri = DL[f"TeamComp_{idx}"]
        g.add((node_uri, RDF.type, DL.TeamComp))
        for hero_uri in hero_uris:
            g.add((node_uri, DL.hasHero, hero_uri))
        g.add((node_uri, DL.teamCompQuality, Literal(classify_team_comp(winrate), datatype=XSD.string)))


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------


def build_ontology(output_path: Path):
    generate_tbox()
    stage_cache, role_cache = populate_static_entities()

    raw_items = fetch_json(API_ENDPOINTS["items"])
    raw_abilities = fetch_json(API_ENDPOINTS["abilities"])
    raw_heroes = fetch_json(API_ENDPOINTS["heroes"])

    items_by_id, items_by_class = populate_items(raw_items, stage_cache)
    heroes_by_id = populate_heroes_and_abilities(
        raw_heroes,
        raw_abilities,
        items_by_id,
        items_by_class,
        role_cache,
        stage_cache,
    )

    populate_matchups(fetch_json(API_ENDPOINTS["hero_matchups"]), DL.GeneralMatchup, "GeneralMatchup", heroes_by_id)
    populate_matchups(fetch_json(API_ENDPOINTS["lane_matchups"]), DL.LaneMatchup, "LaneMatchup", heroes_by_id)
    populate_synergies(fetch_json(API_ENDPOINTS["hero_synergies"]), heroes_by_id)
    #populate_team_comps(fetch_json(API_ENDPOINTS["team_comps"]), heroes_by_id)

    g.serialize(destination=str(output_path), format="turtle")

# ---------------------------------------------------------------------------
# Pre-generate schema 
# ---------------------------------------------------------------------------

SCHEMA_QUERY = """
    PREFIX dl:  <http://deadlock-guide.org/deadlock#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

    SELECT DISTINCT ?sType ?pred ?oType WHERE {
        ?s a ?sType ;
           ?pred ?o .
        ?o a ?oType .
        FILTER(?pred != rdf:type)
        FILTER(STRSTARTS(STR(?sType), STR(dl:)))
        FILTER(STRSTARTS(STR(?pred), STR(dl:)))
        FILTER(STRSTARTS(STR(?oType), STR(dl:)))
    }
    """

def create_schema_summary(graph: rdflib.Graph) -> list[str]:
    graph.bind("dl", DL)
    schema_summary = set()
    for row in graph.query(SCHEMA_QUERY):
        s_name = graph.qname(row.sType)
        p_name = graph.qname(row.pred)
        o_name = graph.qname(row.oType)
        schema_summary.add(f"{s_name} --[{p_name}]--> {o_name}")
    return sorted(schema_summary)


def createAndWriteSchemaEssence(graph):
    with open("./ontology/schema_summary.json", "w", encoding="utf-8") as f:
        json.dump(create_schema_summary(graph), f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    ttl_path = "./ontology/deadlock_kb.ttl"
    build_ontology(ttl_path)

    graph = rdflib.Graph()
    graph.parse(ttl_path, format="turtle")
    createAndWriteSchemaEssence(graph)