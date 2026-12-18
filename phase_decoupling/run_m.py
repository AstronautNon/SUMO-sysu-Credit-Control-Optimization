"""Fixed-cycle M1/M2/M3 screening, using the same arrivals as R3."""
import csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import allred as sim

# Two-letter movements denote origin and destination. B is gated at U.
C = {'CA', 'CC', 'CB'}
LEFT = {'CA', 'CC'}
B = {'BA', 'BC'}
A = {'AB', 'AC', 'AA'}
PLANS = {
    'M1': [(9,C), (10,LEFT), (29,B), (28,A)],
    'M2': [(8,C), (9,LEFT), (27,B), (8,{'AC','AA'}), (18,A)],
    'M3': [(9,C), (10,LEFT | {'AC'}), (29,B), (28,A)],
}


def build(name, plan):
    net = ET.parse('upload/T.net.xml')
    links = sorted(net.findall("connection[@tl='T']"), key=lambda c: int(c.get('linkIndex')))
    labels = [c.get('from')[0] + c.get('to')[0] for c in links]
    assert labels == ['CB','CA','CA','CC','AC','AB','AB','AA']
    assert set.union(*(group for _,group in plan)) == set(labels) | B
    assert sum(t+6 for t,_ in plan) == 100
    for tl in net.findall('tlLogic'):
        node = tl.get('id')
        tl[:] = []
        for i,(seconds,group) in enumerate(plan):
            following = plan[(i+1) % len(plan)][1]
            assert not (group & B) or group == B
            assert not ('CA' in group and group & {'AA','AB'})
            for duration,color in [(seconds,'G'),(3,'y'),(3,'r')]:
                if node == 'T':
                    state = ''.join('G' if m in group & following else
                                    color if m in group else 'r' for m in labels)
                else:
                    assert node in ('U','D')
                    conflict = B if node == 'U' else {'AB','CB'}
                    blocked = group & conflict or (color == 'r' and following & conflict)
                    vehicles = (color if group == B else 'r') * 5 if node == 'U' else ''
                    state = vehicles + ('r' if blocked else 'G')
                ET.SubElement(tl,'phase',duration=str(duration),state=state)
        for i in range(2,len(tl),3):
            if node != 'T':
                sim.check_gap(tl,i)
                continue
            before, after = tl[i-2].get('state'), tl[(i+1)%len(tl)].get('state')
            for k,(a,b) in enumerate(zip(before,after)):
                expected = 'GG' if a == b == 'G' else 'yr' if a == 'G' else 'rr'
                assert tl[i-1].get('state')[k] + tl[i].get('state')[k] == expected
    sim.save(net,sim.out/(name+'.net.xml'))
    cfg = ET.parse('phase_decoupling/R3.sumocfg')
    cfg.find('input/net-file').set('value',name+'.net.xml')
    sim.save(cfg,sim.out/(name+'.sumocfg'))


def write_csv(path,rows,fields):
    with path.open('w',newline='',encoding='utf-8') as f:
        writer = csv.DictWriter(f,fieldnames=fields,lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    sim.out = Path('phase_decoupling')
    sim.w = Path('work') / sim.out
    sim.w.mkdir(parents=True,exist_ok=True)
    for name,plan in PLANS.items():
        build(name,plan)
    rows = []
    with ThreadPoolExecutor(3) as pool:
        for seed in range(42,52):
            sim.demand(seed)
            batch = list(pool.map(lambda name: sim.run(name,seed), PLANS))
            rows.extend(batch)
            print(seed,[(r['case'],r['collisions'],r['teleports']) for r in batch],flush=True)
    write_csv(sim.out/'m_results.csv',rows,list(rows[0]))
    fields = sorted({'case','seed','time','type'} | {k for e in sim.events for k in e})
    write_csv(sim.out/'m_events.csv',sorted(sim.events,key=lambda e:(e['seed'],e['case'])),fields)
