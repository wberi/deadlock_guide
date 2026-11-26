CLASS_NAMES = [
    "Hero",
    "Ability",
    "Item",
    "Role",
    "GameStage",
    "Strategy",
    "Situation",
    "MapEntity",
    "GeneralMatchup",
    "LaneMatchup",
    "TeamComp",
    "Stat",
    "StatusEffect",
    "Synergy",
]

STATS = {
    "WeaponDamage": ["GunDamage", "PhysicalDamage"],
    "SpiritDamage": ["MagicDamage"],
    "MeleeDamage": []
}

STATUS_EFFECTS = [
    "Barrier",
    "FireRateBuff",
    "HealthRegeneration",
    "Invincibility",
    "Lifesteal",
    "MovementSpeedBuff",
    "ResistanceBuff",
    "SpiritPowerBuff",
    "Stealth",
    "HiddenOnMinimap",
    "Unstoppable",
    "WeaponDamageBuff",
    "Bleed",
    "Burn",
    "Curse",
    "DamageOutputReduction",
    "Disarm",
    "Displace",
    "HealingReduction",
    "Immobilized",
    "MovementSilence",
    "MovementSlow",
    "Silence",
    "Sleep",
    "Stun",
    "TimeStop",
]

EXCLUDED_HEROES = {
    "TrainingDummy",
    "Training Dummy",
    "GenericPerson",
    "Generic Person",
    "SilverTransformed",
    "Silver (Transformed)",
}

EXCLUDED_HERO_SUBSTRINGS = (
    "dummy",
    "generic",
    "transformed",
)

VALID_ABILITY_SLOTS = {
    "signature1",
    "signature2",
    "signature3",
    "signature4",
}

VALID_ABILITY_TYPES = {
    "signature",
    "ultimate",
}

EXCLUDED_ABILITY_KEYWORDS = (
    "zipline",
    "zip line",
    "climb",
    "rope",
    "pick up",
    "pickup",
    "mantle",
    "slide",
    "jump",
    "dash",
    "melee",
    "reload",
    "trooper",
)

STATUS_EFFECT_METADATA = {
    "Barrier": {
        "isBuff": True,
        "description": "Absorbs incoming bullet, spirit, or all damage up to a threshold.",
    },
    "FireRateBuff": {
        "isBuff": True,
        "description": "Increases weapon firing speed.",
    },
    "HealthRegeneration": {
        "isBuff": True,
        "description": "Restores health over time or grants flat health recovery.",
    },
    "Invincibility": {
        "isBuff": True,
        "description": "Prevents all incoming damage and targeting.",
    },
    "Lifesteal": {
        "isBuff": True,
        "description": "Heals the attacker for a percentage of bullet or spirit damage dealt.",
    },
    "MovementSpeedBuff": {
        "isBuff": True,
        "description": "Increases movement or sprint velocity.",
    },
    "ResistanceBuff": {
        "isBuff": True,
        "description": "Increases bullet, spirit, or debuff resistance.",
    },
    "SpiritPowerBuff": {
        "isBuff": True,
        "description": "Increases spirit power and ability scaling.",
    },
    "Stealth": {
        "isBuff": True,
        "description": "Renders the unit invisible to enemies.",
    },
    "HiddenOnMinimap": {
        "isBuff": True,
        "description": "Conceals the unit from enemy minimap detection.",
    },
    "Unstoppable": {
        "isBuff": True,
        "description": "Grants immunity to crowd control and debuff effects.",
    },
    "WeaponDamageBuff": {
        "isBuff": True,
        "description": "Increases weapon and bullet damage output.",
    },
    "Bleed": {
        "isBuff": False,
        "description": "Inflicts physical damage over time.",
    },
    "Burn": {
        "isBuff": False,
        "description": "Inflicts spirit or fire damage over time.",
    },
    "Curse": {
        "isBuff": False,
        "description": "Silences, disarms, mutes items, and interrupts the target.",
    },
    "DamageOutputReduction": {
        "isBuff": False,
        "description": "Reduces the target's outgoing weapon or spirit damage.",
    },
    "Disarm": {
        "isBuff": False,
        "description": "Prevents the target from firing their weapon.",
    },
    "Displace": {
        "isBuff": False,
        "description": "Forcibly knocks back, pulls, launches, or repositions the target.",
    },
    "HealingReduction": {
        "isBuff": False,
        "description": "Reduces health regeneration, healing, and lifesteal received.",
    },
    "Immobilized": {
        "isBuff": False,
        "description": "Roots or tethers the target in place, preventing movement.",
    },
    "MovementSilence": {
        "isBuff": False,
        "description": "Prevents the target from using movement abilities and dashes.",
    },
    "MovementSlow": {
        "isBuff": False,
        "description": "Reduces the target's movement speed.",
    },
    "Silence": {
        "isBuff": False,
        "description": "Prevents the target from casting abilities.",
    },
    "Sleep": {
        "isBuff": False,
        "description": "Incapacitates the target until the duration ends or they take damage.",
    },
    "Stun": {
        "isBuff": False,
        "description": "Completely incapacitates the target and interrupts actions.",
    },
    "TimeStop": {
        "isBuff": False,
        "description": "Freezes the target in stasis, halting all actions and timers.",
    },
}

STAT_KEYWORDS = {
    "WeaponDamage": [
        "weapon damage",
        "bullet damage",
        "gun damage",
        "physical damage",
        "weapon power",
        "headshot",
        "ammo",
    ],
    "SpiritDamage": [
        "spirit damage",
        "magic damage",
        "tech damage",
        "ability damage",
    ],
    "MeleeDamage": [
        "melee damage",
        "heavy melee",
        "light melee",
        "melee attack",
    ],
}

STATUS_EFFECT_KEYWORDS = {
    "Barrier": ["barrier", "bullet shield", "spirit shield", "damage shield"],
    "FireRateBuff": ["fire rate", "firerate", "attack speed"],
    "HealthRegeneration": ["health regen", "hp regen", "heal", "restores health", "regeneration"],
    "Invincibility": ["invincible", "invulnerable", "immune to damage"],
    "Lifesteal": ["lifesteal", "life steal", "bullet lifesteal", "spirit lifesteal"],
    "MovementSpeedBuff": ["movement speed", "move speed", "sprint speed", "bonus speed"],
    "ResistanceBuff": ["bullet resist", "spirit resist", "debuff resist", "damage resistance"],
    "SpiritPowerBuff": ["spirit power", "tech power", "bonus spirit"],
    "Stealth": ["stealth", "invisible", "invisibility"],
    "HiddenOnMinimap": ["hidden on minimap", "minimap", "off the radar"],
    "Unstoppable": ["unstoppable", "debuff immune", "cc immune"],
    "WeaponDamageBuff": ["bonus weapon damage", "bonus bullet damage", "weapon damage"],
    "Bleed": ["bleed", "bleeding", "hemorrhage"],
    "Burn": ["burn", "burning", "ignite", "afterburn"],
    "Curse": ["curse", "cursed", "hex"],
    "DamageOutputReduction": ["damage reduction", "reduces damage", "damage output", "fire rate slow"],
    "Disarm": ["disarm", "disarmed", "cannot fire"],
    "Displace": ["knockback", "knock back", "knock up", "knockup", "pull", "pulls", "launch", "push", "displace"],
    "HealingReduction": ["healing reduction", "heal reduction", "reduces healing", "anti-heal", "heal amp"],
    "Immobilized": ["immobilize", "immobilized", "root", "rooted", "tether"],
    "MovementSilence": ["movement silence", "silences movement", "prevents movement abilities"],
    "MovementSlow": ["movement slow", "move slow", "slows", "slowed", "slow percent"],
    "Silence": ["silence", "silenced", "silences"],
    "Sleep": ["sleep", "asleep", "drowsy"],
    "Stun": ["stun", "stunned", "stuns"],
    "TimeStop": ["time stop", "stasis", "frozen in time"],
}

COUNTERS = {
    "WeaponDamage": {
        "stats": [],
        "status_effects": ["Barrier"],
    },
    "SpiritDamage": {
        "stats": [],
        "status_effects": ["Barrier"],
    },
    "MeleeDamage": {
        "stats": [],
        "status_effects": ["Barrier"],
    },
    "Barrier": {
        "stats": ["WeaponDamage", "SpiritDamage", "MeleeDamage"],
        "status_effects": ["Bleed", "Burn"],
    },
    "Invincibility": {
        "stats": ["WeaponDamage", "SpiritDamage", "MeleeDamage"],
        "status_effects": ["Bleed", "Burn", "Stun", "Curse"],
    },
    "ResistanceBuff": {
        "stats": ["WeaponDamage", "SpiritDamage", "MeleeDamage"],
        "status_effects": ["Bleed", "Burn"],
    },
    "Unstoppable": {
        "stats": [],
        "status_effects": [
            "Curse",
            "Disarm",
            "Displace",
            "Immobilized",
            "MovementSilence",
            "MovementSlow",
            "Silence",
            "Sleep",
            "Stun",
            "TimeStop",
        ],
    },
    "Curse": {
        "stats": ["WeaponDamage", "SpiritDamage"],
        "status_effects": ["SpiritPowerBuff", "WeaponDamageBuff", "FireRateBuff"],
    },
    "DamageOutputReduction": {
        "stats": ["WeaponDamage", "SpiritDamage"],
        "status_effects": ["FireRateBuff", "WeaponDamageBuff", "SpiritPowerBuff"],
    },
    "Disarm": {
        "stats": ["WeaponDamage"],
        "status_effects": ["FireRateBuff", "WeaponDamageBuff"],
    },
    "HealingReduction": {
        "stats": [],
        "status_effects": ["HealthRegeneration", "Lifesteal"],
    },
    "Immobilized": {
        "stats": ["MeleeDamage"],
        "status_effects": ["MovementSpeedBuff"],
    },
    "MovementSilence": {
        "stats": ["MeleeDamage"],
        "status_effects": ["MovementSpeedBuff"],
    },
    "MovementSlow": {
        "stats": ["MeleeDamage"],
        "status_effects": ["MovementSpeedBuff"],
    },
    "Silence": {
        "stats": ["SpiritDamage"],
        "status_effects": ["SpiritPowerBuff"],
    },
    "Sleep": {
        "stats": ["WeaponDamage", "SpiritDamage", "MeleeDamage"],
        "status_effects": ["MovementSpeedBuff", "FireRateBuff"],
    },
    "Stun": {
        "stats": ["WeaponDamage", "SpiritDamage", "MeleeDamage"],
        "status_effects": ["MovementSpeedBuff", "FireRateBuff"],
    },
    "TimeStop": {
        "stats": ["WeaponDamage", "SpiritDamage", "MeleeDamage"],
        "status_effects": ["MovementSpeedBuff", "FireRateBuff"],
    },
}

PROPERTY_METADATA = {
    "name": {
        "type": "DatatypeProperty",
        "range": "xsd:string",
    },
    "playstyle": {
        "type": "DatatypeProperty",
        "domain": "Hero",
        "range": "xsd:string",
    },
    "hasRole": {
        "type": "ObjectProperty",
        "domain": "Hero",
        "range": "Role",
    },
    "hasAbility": {
        "type": "ObjectProperty",
        "domain": "Hero",
        "range": "Ability",
    },
    "category": {
        "type": "DatatypeProperty",
        "range": "xsd:string",
    },
    "tier": {
        "type": "DatatypeProperty",
        "domain": "Item",
        "range": "xsd:integer",
    },
    "price": {
        "type": "DatatypeProperty",
        "domain": "Item",
        "range": "xsd:integer",
    },
    "buildsFrom": {
        "type": "ObjectProperty",
        "domain": "Item",
        "range": "Item",
        "inverse": "buildsTo",
    },
    "buildsTo": {
        "type": "ObjectProperty",
        "domain": "Item",
        "range": "Item",
        "inverse": "buildsFrom",
    },
    "usesStat": {
        "type": "ObjectProperty",
        "range": "Stat",
    },
    "countersStat": {
        "type": "ObjectProperty",
        "range": "Stat",
    },
    "usesStatusEffect": {
        "type": "ObjectProperty",
        "range": "StatusEffect",
    },
    "countersStatusEffect": {
        "type": "ObjectProperty",
        "range": "StatusEffect",
    },
    "recommendedStage": {
        "type": "ObjectProperty",
        "range": "GameStage",
    },
    "recommendedRole": {
        "type": "ObjectProperty",
        "domain": "Strategy",
        "range": "Role",
    },
    "applicableInSituation": {
        "type": "ObjectProperty",
        "domain": "Strategy",
        "range": "Situation",
    },
    "targetsEntity": {
        "type": "ObjectProperty",
        "domain": "Strategy",
        "range": "MapEntity",
    },
    "strongAgainstRole": {
        "type": "ObjectProperty",
        "domain": "Role",
        "range": "Role",
        "inverse": "weakAgainstRole",
    },
    "weakAgainstRole": {
        "type": "ObjectProperty",
        "domain": "Role",
        "range": "Role",
        "inverse": "strongAgainstRole",
    },
    "strongInStage": {
        "type": "ObjectProperty",
        "domain": "Role",
        "range": "GameStage",
    },
    "stageBeginTime": {
        "type": "DatatypeProperty",
        "domain": "GameStage",
        "range": "xsd:integer",
    },
    "stageEndTime": {
        "type": "DatatypeProperty",
        "domain": "GameStage",
        "range": "xsd:integer",
    },
    "favoredItem":{
        "type": "ObjectProperty",
        "domain": "Hero",
        "range": "Item",
    },
    "atAdvantage": {
        "type": "ObjectProperty",
        "range": "Hero"
    },
    "atDisadvantage": {
        "type": "ObjectProperty",
        "range": "Hero"
    },
    "matchupQuality": {
        "type": "DatatypeProperty",
        "range": "xsd:string",
    },
    "hasHero": {
        "type": "ObjectProperty",
        "range": "Hero",
    },
    "teamCompQuality": {
        "type": "DatatypeProperty",
        "domain": "TeamComp",
        "range": "xsd:string",
    },
    "synergyQuality": {
        "type": "DatatypeProperty",
        "domain": "Synergy",
        "range": "xsd:string",
    },
    "isBuff":{
        "type": "DatatypeProperty",
        "domain": "StatusEffect",
        "range": "xsd:boolean",
    },
    "description":{
        "type": "DatatypeProperty",
        "domain": "StatusEffect",
        "range": "xsd:string",
    }

}

ROLE_METADATA = {
    "Marksman": {
        "strongAgainstRole": ["Brawler", "Healer"],
        "weakAgainstRole": ["Assassin", "Mystic"],
        "strongInStage": ["LateGame"],
    },
    "Brawler": {
        "strongAgainstRole": ["Assassin", "Healer"],
        "weakAgainstRole": ["Marksman", "Mystic"],
        "strongInStage": ["Laning", "MidGame"],
    },
    "Mystic": {
        "strongAgainstRole": ["Brawler", "Marksman"],
        "weakAgainstRole": ["Assassin", "Healer"],
        "strongInStage": ["MidGame"],
    },
    "Assassin": {
        "strongAgainstRole": ["Marksman", "Mystic"],
        "weakAgainstRole": ["Brawler", "Healer"],
        "strongInStage": ["Laning", "MidGame"],
    },
    "Healer": {
        "strongAgainstRole": ["Marksman", "Assassin"],
        "weakAgainstRole": ["Brawler", "Mystic"],
        "strongInStage": ["Laning", "MidGame", "LateGame"],
    },
}

ITEM_CATEGORIES = {
    "Weapon": "Weapon",
    "Spirit": "Tech",
    "Vitality": "Armor",
}

TIER_TO_STAGES = {
    1: ["Laning"],
    2: ["Laning", "MidGame"],
    3: ["MidGame", "LateGame"],
    4: ["LateGame"],
}

SITUATIONS = [
    "WavePushed",
    "WaveUnderObjective",
    "WaitingForWave",
    "AheadInSouls",
    "BehindInSouls",
    "HighUnspentSouls",
    "HasHauntedSouls",
    "ItemPowerSpikeReady",
    "LaneControl",
    "PowerSpikeReached",
    "SafeFarmingWindow",
    "LowHealth",
    "LowHealthOrAmmo",
    "AbilitiesUsed",
    "UltimateReady",
    "TeammateUltimateReady",
    "EnemyUltimateReady",
    "NumericalAdvantage",
    "Outnumbered",
    "TeamfightWon",
    "TeamGrouped",
    "TeamSplit",
    "EnemyTeamDead",
    "TeamDead",
    "EnemyLanerDead",
    "EnemyLanerBacked",
    "LanePartnerPresent",
    "LanePartnerMissing",
    "LanePartnerDead",
    "EnemyIsolated",
    "EnemyOverextended",
    "EnemiesDistracted",
    "EnemiesMissing",
    "MapControl",
    "JungleControl",
    "RotatingBetweenLanes",
    "VisionAdvantage",
    "EvenGameState",
    "NoObjectivesUp",
    "PreparingObjective",
    "ObjectiveUnderAttack",
    "WalkersDestroyed",
    "GuardiansDestroyed",
    "EnemyGuardiansDestroyed",
    "EnemyWalkersDestroyes",
    "BaseGuardiansDestroyed",
    "EnemyBaseGuardiansDestroyed",
    "ShrinesDestroyed",
    "EnemyShrinesDestroyed",
    "RejuvenatorActive",
    "EnemyHasRejuvenator",
    "UrnSpawned",
    "EnemyDeliveringUrn",
    "TeamDeliveringUrn",
]

MAP_ENTITIES = {
    "CampTier1": ["Tier 1 Camp", "Small Camp"],
    "CampTier2": ["Tier 2 Camp", "Medium Camp"],
    "CampTier3": ["Tier 3 Camp", "Large Camp"],
    "TrooperWave": ["Lane Wave", "Creep Wave"],
    "BreakableBoxes": ["Boxes", "Crates"],
    "SinnerSacrifice": ["Sinners", "Sinner's Sacrifice"],
    "Midboss": ["Mid Boss"],
    "Guardian": ["Lane Guardian"],
    "Walker": ["Lane Walker"],
    "BaseGuardian": ["Base Guardians"],
    "Shrine": ["Shrines"],
    "Patron": ["Weakened Patron"],
    "SoulUrn": ["Urn"],
    "UnstableRift": ["Rift"]
}

STRATEGY_METADATA = {
    "ClearCampTier1": {
        "recommendedRole": ["Marksman", "Brawler", "Mystic", "Assassin", "Healer"],
        "recommendedStage": ["Laning", "MidGame"],
        "applicableInSituation": ["WavePushed", "WaitingForWave", "SlightlyBehind", "LowHealth", "TeamfightWon", "JungleControl", "VisionAdvantage", "EnemiesDistracted", "SafeFarmingWindow"],
        "targetsEntity": ["CampTier1"],
    },
    "ClearCampTier2": {
        "recommendedRole": ["Marksman", "Brawler", "Mystic", "Assassin"],
        "recommendedStage": ["Laning", "MidGame", "LateGame"],
        "applicableInSituation": ["WavePushed", "LowHealth", "TeamfightWon", "JungleControl", "VisionAdvantage", "EnemiesDistracted", "SafeFarmingWindow"],
        "targetsEntity": ["CampTier2"],
    },
    "ClearCampTier3": {
        "recommendedRole": ["Marksman", "Brawler", "Mystic"],
        "recommendedStage": ["MidGame", "LateGame"],
        "applicableInSituation": ["MapControl", "AheadInSouls", "NoObjectivesUp", "TeamfightWon", "JungleControl", "VisionAdvantage", "EnemiesDistracted", "SafeFarmingWindow"],
        "targetsEntity": ["CampTier3"],
    },
    "ClearWave": {
        "recommendedRole": ["Mystic", "Marksman", "Brawler"],
        "recommendedStage": ["Laning", "MidGame", "LateGame"],
        "applicableInSituation": ["WaveUnderObjective", "BehindInSouls", "AheadInSouls", "NoObjectivesUp", "VisionAdvantage", "LaneControl"],
        "targetsEntity": ["TrooperWave"],
    },
    "DoBoxes": {
        "recommendedRole": ["Assassin", "Brawler", "Mystic", "Marksman", "Healer"],
        "recommendedStage": ["Laning", "MidGame", "LateGame"],
        "applicableInSituation": ["RotatingBetweenLanes", "WaitingForWave", "SlightlyBehind"],
        "targetsEntity": ["BreakableBoxes"],
    },
    "DoSinners": {
        "recommendedRole": ["Brawler", "Assassin", "Marksman", "Mystic", "Healer"],
        "recommendedStage": ["MidGame", "LateGame"],
        "applicableInSituation": ["JungleControl", "RotatingBetweenLanes", "BehindInSouls", "AheadInSouls", "SlightlyBehind"],
        "targetsEntity": ["SinnerSacrifice"],
    },
    "Push": {
        "recommendedRole": ["Marksman", "Brawler", "Mystic", "Healer"],
        "recommendedStage": ["MidGame", "LateGame"],
        "applicableInSituation": ["EnemiesDead", "NumericalAdvantage", "WavePushed", "TeamGrouped", "UltimateReady", "EnemiesDistracted", "MapControl"],
        "targetsEntity": ["TrooperWave"],
    },
    "Defend": {
        "recommendedRole": ["Mystic", "Marksman", "Brawler", "Healer"],
        "recommendedStage": ["Laning", "MidGame", "LateGame"],
        "applicableInSituation": ["Outnumbered", "BehindInSouls", "ObjectiveUnderAttack"],
    },
    "Retreat": {
        "recommendedRole": ["Assassin", "Marksman", "Mystic", "Brawler", "Healer"],
        "recommendedStage": ["Laning", "MidGame", "LateGame"],
        "applicableInSituation": ["LowHealth", "Outnumbered", "AbilitiesUsed", "EnemiesMissing", "TeamfigthWon", "LanePartnerMissing", "LanePartnerDead"],
    },
    "Regroup": {
        "recommendedRole": ["Brawler", "Mystic", "Marksman", "Assassin", "Healer"],
        "recommendedStage": ["MidGame", "LateGame"],
        "applicableInSituation": ["TeamSplit", "PreparingObjective"],
    },
    "Roam": {
        "recommendedRole": ["Assassin", "Brawler", "Mystic"],
        "recommendedStage": ["Laning", "MidGame"],
        "applicableInSituation": ["WavePushed", "EnemyOverextended", "PowerSpikeReached"],
    },
    "HuntDownHero": {
        "recommendedRole": ["Assassin", "Brawler"],
        "recommendedStage": ["MidGame", "LateGame"],
        "applicableInSituation": ["EnemyIsolated", "AheadInSouls", "VisionAdvantage"],
    },
    "KillMidboss": {
        "recommendedRole": ["Marksman", "Brawler", "Mystic", "Assassin", "Healer"],
        "recommendedStage": ["MidGame", "LateGame"],
        "applicableInSituation": ["EnemiesDead", "TeamfightWon", "NumericalAdvantage"],
        "targetsEntity": ["Midboss"],
    },
    "KillGuardian": {
        "recommendedRole": ["Marksman", "Brawler", "Mystic", "Assassin", "Healer"],
        "recommendedStage": ["Laning", "MidGame"],
        "applicableInSituation": ["EnemyLanerDead", "EnemyLanerBacked", "WavePushed"],
        "targetsEntity": ["Guardian"],
    },
    "KillWalker": {
        "recommendedRole": ["Marksman", "Brawler", "Mystic", "Healer"],
        "recommendedStage": ["MidGame", "LateGame"],
        "applicableInSituation": ["NumericalAdvantage", "LaneControl", "EnemiesDistracted"],
        "targetsEntity": ["Walker"],
    },
    "KillBaseGuardian": {
        "recommendedRole": ["Marksman", "Brawler", "Mystic", "Healer"],
        "recommendedStage": ["MidGame", "LateGame"],
        "applicableInSituation": ["TeamfightWon", "RejuvenatorActive", "WalkersDestroyed"],
        "targetsEntity": ["BaseGuardian"],
    },
    "KillShrine": {
        "recommendedRole": ["Marksman", "Brawler", "Mystic", "Healer"],
        "recommendedStage": ["LateGame"],
        "applicableInSituation": ["EnemiesDead", "BaseGuardiansDestroyed", "TeamfightWon", "RejuvenatorActive"],
        "targetsEntity": ["Shrine"],
    },
    "KillPatron": {
        "recommendedRole": ["Marksman", "Brawler", "Mystic", "Assassin", "Healer"],
        "recommendedStage": ["LateGame"],
        "applicableInSituation": ["ShrinesDestroyed", "EnemiesDead", "RejuvenatorActive"],
        "targetsEntity": ["Patron"],
    },
    "DeliverUrn": {
        "recommendedRole": ["Assassin", "Brawler"],
        "recommendedStage": ["MidGame", "LateGame"],
        "applicableInSituation": ["MapControl", "NumericalAdvantage", "UrnSpawned"],
        "targetsEntity": ["SoulUrn"],
    },
    "ContestRift": {
        "recommendedRole": ["Brawler", "Mystic", "Assassin", "Healer"],
        "recommendedStage": ["MidGame", "LateGame"],
        "applicableInSituation": ["EvenGameState", "TeamGrouped", "NumericalAdvantage", "VisionAdvantage", "EnemiesDead", "EnemiesDistracted"],
        "targetsEntity": ["UnstableRift"],
    },
    "GoShop": {
        "recommendedRole": ["Marksman", "Brawler", "Mystic", "Assassin", "Healer"],
        "recommendedStage": ["Laning", "MidGame", "LateGame"],
        "applicableInSituation": ["HighUnspentSouls", "LowHealthOrAmmo", "WavePushed", "ItemPowerSpikeReady"],
    },
}

GAME_STAGES = {
    "Laning": {
        "stageBeginTime": 0,
        "stageEndTime": 10,
    },
    "MidGame": {
        "stageBeginTime": 11,
        "stageEndTime": 40,
    },
    "LateGame": {
        "stageBeginTime": 41,
        "stageEndTime": 60,
    },
}