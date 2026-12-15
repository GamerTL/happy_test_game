import json
from dataclasses import asdict
from datetime import datetime
from math import isfinite
from pathlib import Path

from battle import Battle, Bullet, Enemy, MAX_HP

SAVES = Path(__file__).parent / "saves"


def slot_path(slot):
    if slot not in (1, 2, 3):
        raise ValueError("Invalid save slot")
    return SAVES / f"slot_{slot}.json"


def save(slot, battle):
    path = slot_path(slot)
    path.parent.mkdir(exist_ok=True)
    data = {"version": 1, "time": datetime.now().isoformat(timespec="seconds"),
            "battle": asdict(battle)}
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, allow_nan=False), encoding="utf-8")
    temp.replace(path)


def load(slot):
    data = json.loads(slot_path(slot).read_text(encoding="utf-8"))
    if data["version"] != 1:
        raise ValueError("Unknown save version")
    stamp = datetime.fromisoformat(data["time"])
    state = data["battle"]
    if set(state) != set(Battle.__dataclass_fields__):
        raise ValueError("Incomplete save")
    state["enemies"] = [Enemy(**item) for item in state["enemies"]]
    state["bullets"] = [Bullet(**item) for item in state["bullets"]]
    battle = Battle(**state)
    if not all(type(n) is int for n in (battle.wave, battle.hp, battle.spawned)):
        raise ValueError("Invalid counters")
    if not (battle.wave >= 1 and 0 < battle.hp <= MAX_HP
            and len(battle.enemies) <= battle.spawned <= 5 * battle.wave):
        raise ValueError("Invalid battle")
    for item in [battle, *battle.enemies, *battle.bullets]:
        for key, value in vars(item).items():
            if key not in ("enemies", "bullets") and not isfinite(value):
                raise ValueError("Invalid number")
    if any(e.distance() < 32 or e.hp <= 0 for e in battle.enemies):
        raise ValueError("Invalid enemy")
    return stamp.strftime("%Y-%m-%d %H:%M:%S"), battle
