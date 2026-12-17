"""Run three paired A-to-C timing plans against identical arrivals."""
import csv, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import allred as sim

sim.out=Path('duration')
sim.w=Path('work/duration')
sim.w.mkdir(exist_ok=True)
plans={'AC15':(16,25,23,15),'AC20':(14,23,22,20),'AC25':(13,21,20,25)}
for name,times in plans.items():
    net=ET.parse('allred/AC.net.xml')
    for tl in net.findall('tlLogic'):
        for i,t in zip((0,3,6,9),times):
            tl[i].set('duration',str(t))
        assert sum(int(p.get('duration')) for p in tl)==100
        sim.check_gap(tl,len(tl)-1)
    sim.save(net,sim.out/(name+'.net.xml'))
    cfg=ET.parse('allred/AC.sumocfg')
    cfg.find('input/net-file').set('value',name+'.net.xml')
    cfg.find('input/gui-settings-file').set('value','../upload/T.settings.xml')
    sim.save(cfg,sim.out/(name+'.sumocfg'))
rows=[]
for seed in range(42,52):
    sim.demand(seed)
    with ThreadPoolExecutor(3) as pool:
        rows.extend(pool.map(lambda name:sim.run(name,seed),plans))
with open(sim.out/'results.csv','w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
print(sim.events)
