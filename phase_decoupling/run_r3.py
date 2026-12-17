"""Build and run the 100 s R3 plan using the shared paired experiment."""
import csv
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import allred as sim


def build():
    net = ET.parse('upload/T.net.xml')
    movements = [{'CA', 'CC'}, {'AA','AC'}, {'AB', 'CB'}]
    # B is gated by U in P2. Check both halves, including U-turn exits.
    flows = [movements[0], movements[1] | {'BA','BC'}, movements[2]]
    for arm in 'ABC':
        for side in (0,1):
            assert any(all(m[side] != arm for m in group) for group in flows)
    foes = net.findall("junction[@id='T']/request")
    for active in ((6,7,8),(0,1,2,3,4,9,12),(5,10,11)):
        assert all(foes[i].get('foes')[-1-j]=='0' for i in active for j in active)
    links = sorted(net.findall("connection[@tl='T']"), key=lambda c: int(c.get('linkIndex')))
    labels = [c.get('from')[0] + c.get('to')[0] for c in links]
    assert labels == ['CB', 'CA', 'CA', 'CC', 'AC', 'AB', 'AB', 'AA']
    for tl in net.findall('tlLogic'):
        node = tl.get('id')
        assert [int(p.get('duration')) for p in tl] == [20,3,3,32,3,3,30,3,3]
        if node == 'T':
            for i, group in enumerate(movements):
                for j, color in enumerate('Gyr'):
                    tl[3*i+j].set('state', ''.join(color if m in group else 'r' for m in labels))
        elif node == 'D':
            for phase, color in zip(tl, 'GGGGGrrrr'):
                phase.set('state', color)
        else:
            # B traffic is controlled upstream at U. Keep S0's B phase.
            assert node == 'U'
            assert [p.get('state') for p in tl] == ['rrrrrG']*2 + ['rrrrrr','GGGGGr','yyyyyr','rrrrrr'] + ['rrrrrG']*3
        for i in (2, 5, 8):
            sim.check_gap(tl, i)
    sim.save(net, sim.out/'R3.net.xml')
    cfg = ET.parse('upload/T.sumocfg')
    cfg.find('input/net-file').set('value', 'R3.net.xml')
    for tag in ('route-files', 'gui-settings-file'):
        item = cfg.find('input/'+tag)
        item.set('value', '../upload/'+item.get('value'))
    sim.save(cfg, sim.out/'R3.sumocfg')


if __name__ == '__main__':
    sim.out = Path('phase_decoupling')
    sim.w = Path('work') / sim.out
    sim.w.mkdir(parents=True, exist_ok=True)
    build()
    rows = []
    for seed in range(42, 52):
        sim.demand(seed)
        row = sim.run('R3', seed)
        rows.append(row)
        print(seed, row['collisions'], row['teleports'], flush=True)
    with (sim.out/'results.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
