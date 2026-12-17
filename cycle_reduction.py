"""Cycle reduction experiment: set C, B and A vehicle green phases to 20 s."""
import csv
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from statistics import mean
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
import allred as sim

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "cycle_reduction"
WORK = ROOT / "work" / "cycle_reduction"
OUT.mkdir(exist_ok=True)
WORK.mkdir(parents=True, exist_ok=True)

DURATIONS = [20, 3, 3, 20, 3, 3, 20, 3, 3]
EVENT_FIELDS = (
    "case collider colliderBack colliderFront colliderSpeed colliderType "
    "lane pos seed time type victim victimBack victimFront victimSpeed victimType"
).split()


def save(tree, path):
    ET.indent(tree)
    tree.write(path, encoding="utf-8")


def build():
    net = ET.parse(ROOT / "upload" / "T.net.xml")
    for tl in net.findall("tlLogic"):
        phases = list(tl)
        assert len(phases) == 9
        assert sum(int(p.get("duration")) for p in phases) == 100
        for phase, duration in zip(phases, DURATIONS):
            phase.set("duration", str(duration))
        assert sum(int(p.get("duration")) for p in phases) == 78
    save(net, OUT / "C20.net.xml")

    cfg = ET.parse(ROOT / "upload" / "T.sumocfg")
    cfg.find("input/net-file").set("value", "C20.net.xml")
    cfg.find("input/route-files").set("value", "../upload/T.rou.xml")
    cfg.find("input/gui-settings-file").set("value", "../upload/T.settings.xml")
    save(cfg, OUT / "C20.sumocfg")


def run(name, seed):
    sim.demand(seed)
    return sim.run(name, seed)


if __name__ == "__main__":
    sim.out = OUT
    sim.w = WORK
    build()
    rows = []

    seed_count = int(sys.argv[1] if len(sys.argv) > 1 else 10)
    for seed in range(42, 42 + seed_count):
        sim.demand(seed)
        with ThreadPoolExecutor(4) as pool:
            rows.extend(pool.map(lambda name: sim.run(name, seed), ["C20"]))
        print(seed, flush=True)

    with open(OUT / "events.csv", "w", newline="") as f:
        fields = sorted({k for e in sim.events for k in e}) or EVENT_FIELDS
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(sim.events)

    with open(OUT / "results.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    print("C20", {k: round(mean(x[k] for x in rows), 2) for k in rows[0] if k not in ("case", "seed")})
