"""Paired J2 comparison with a 20 s all-pedestrian phase, cycle 123 s.

The S0 baseline (C/B/A green 20/32/30 s, 3 s yellow + 3 s all-red each,
cycle 100 s) is kept unchanged.  A 20 s phase with all vehicles red and
both J2 pedestrian links green is inserted after C, B or A, followed by
a 3 s all-red clearance: cycle 100 + 20 + 3 = 123 s.  A J2 pedestrian
link stays green through a 3 s all-red only when it is green in the
phases on both sides of that clearance.  Python 3.10+, SUMO 1.29.0.
"""
import csv, os, random, subprocess, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from statistics import mean
import xml.etree.ElementTree as ET
os.chdir(Path(__file__).resolve().parent)
out=Path('allred_over100s')
out.mkdir(exist_ok=True)
w=Path('work/allred_over100s')
w.mkdir(parents=True,exist_ok=True)

ORDER='CBA'
S0_GREEN={'C':20,'B':32,'A':30}   # S0 vehicle greens, unchanged
CYCLE=123

def save(tree,path):
    ET.indent(tree)
    tree.write(path,encoding='utf-8')

def ped_flags(a):
    # J2 上段 (U last link) is green during C and A; 下段 (D) during B.
    return a!='B',a=='B'

def phases_over100(name):
    """(duration, source phase index, U flag, D flag) for CB, BA or AC."""
    phases=[]
    for i,a in enumerate(ORDER):
        u,d=ped_flags(a)
        phases.extend([(S0_GREEN[a],3*i,u,d),(3,3*i+1,u,d)])
        nu,nd=ped_flags(ORDER[(i+1)%3])
        if name[0]==a:
            # yellow -> original 3 s all-red (J2 continuous) -> 20 s all-ped
            # -> new 3 s all-red, green only where the next green phase is green too
            phases.extend([(3,3*i+2,u,d),(20,3*i+2,True,True),(3,3*i+2,nu,nd)])
        else:
            phases.append((3,3*i+2,u and nu,d and nd))
    assert sum(p[0] for p in phases)==CYCLE
    assert sum(p[0] for p in phases if p[2] and p[3])==20
    return phases

def check_states(tl,vehicle):
    """Check the 3 s vehicle all-red: keep G only if both sides are G."""
    for i,p in enumerate(tl):
        if p.get('duration')!='3' or any(c!='r' for c in vehicle[i]):
            continue
        prev=tl[i-1].get('state')[-1]=='G'
        nxt=tl[(i+1)%len(tl)].get('state')[-1]=='G'
        assert (p.get('state')[-1]=='G')==(prev and nxt), (tl.get('id'),i)

def build(name):
    net=ET.parse('upload/T.net.xml')
    if name!='S0':
        phases=phases_over100(name)
        for tl in net.findall('tlLogic'):
            j=tl.get('id')
            old=[x.get('state') for x in tl]
            tl[:]=[]
            for dur,k,u,d in phases:
                s=old[k]
                if j!='T':s=s[:-1]+('G' if (u if j=='U' else d) else 'r')
                ET.SubElement(tl,'phase',duration=str(dur),state=s)
        tls={tl.get('id'):tl for tl in net.findall('tlLogic')}
        # T covers C and A vehicle links; U's first five links cover B;
        # U's last link and all of D are pedestrian links.
        vehicle=[tls['T'][i].get('state')+tls['U'][i].get('state')[:-1]
                 for i in range(len(phases))]
        for tl in net.findall('tlLogic'):
            check_states(tl,vehicle)
            assert sum(int(x.get('duration')) for x in tl)==CYCLE
        u=net.find("tlLogic[@id='U']"); d=net.find("tlLogic[@id='D']")
        both=[i for i in range(len(u))
              if u[i].get('state')[-1]=='G' and d[i].get('state')[-1]=='G']
        assert len(both)==1 and u[both[0]].get('duration')=='20'
    save(net,out/(name+'.net.xml'))
    cfg=ET.parse('upload/T.sumocfg')
    cfg.find('input/net-file').set('value',name+'.net.xml')
    cfg.find('input/route-files').set('value','../upload/T.rou.xml')
    cfg.find('input/gui-settings-file').set('value','../upload/T.settings.xml')
    save(cfg,out/(name+'.sumocfg'))

def demand(seed):
    r=ET.parse('upload/T.rou.xml')
    rng=random.Random(seed)
    for v in r.getroot():
        if seed!=42 and 'depart' in v.attrib:
            span=300 if v.tag=='vehicle' else 60
            v.set('depart',str(int(float(v.get('depart'))//span)*span+rng.randrange(span*5)/5))
    r.getroot()[:]=sorted(r.getroot(),key=lambda v:float(v.get('depart','-1')))
    save(r,w/'flow.xml')

def run(name,seed):
    wd=w/name
    wd.mkdir(exist_ok=True)
    subprocess.run(['sumo','-c',str(out/(name+'.sumocfg')),'-r',str(w/'flow.xml'),
        '--seed',str(seed),'--no-step-log','--collision.check-junctions',
        '--collision-output',str(wd/'coll.xml'),'--tripinfo-output',str(wd/'trips.xml'),
        '--fcd-output',str(wd/'trace.xml'),'--log',str(wd/'log')],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT)
    cars=ET.parse(wd/'trips.xml').findall('tripinfo')
    record=dict(case=name,seed=seed,cars=len(cars),collisions=len(ET.parse(wd/'coll.xml').findall('collision')),
                teleports=(wd/'log').read_text().count('Teleporting vehicle'))
    assert len(cars)==821
    for a in ['','A','B','C']:
        group=[x for x in cars if x.get('id').startswith(a)]
        for key in ['waitingTime','timeLoss']:
            record[(a or 'all')+'_'+key]=mean(float(x.get(key)) for x in group)
    record['stop_pct']=100*mean(float(x.get('waitingTime'))>0 for x in cars)
    for x in ET.parse(wd/'coll.xml').findall('collision'):
        events.append(dict(case=name,seed=seed,**x.attrib))
    peaks=dict.fromkeys('ABC',0)
    people={}
    peak=0
    for _,s in ET.iterparse(wd/'trace.xml'):
        if s.tag!='timestep':continue
        stopped=dict.fromkeys('ABC',0)
        for v in s.findall('vehicle'):
            if float(v.get('speed'))<.1:
                edge=v.get('lane').rsplit('_',1)[0]
                if edge in ('Ain','Bin','Bpre','Cin'):stopped[edge[0]]+=1
        for a in peaks:peaks[a]=max(peaks[a],stopped[a])
        occ=0
        for x in s.findall('person'):
            key=x.get('id')
            edge=x.get('edge')
            p=people.setdefault(key,[[],0,0,0])
            if edge in (':U_c0',':D_c0'):
                if edge not in p[0]:p[0].append(edge)
            elif len(p[0])==1:
                occ+=1
                p[1]+=float(x.get('speed'))<.1
                p[2]+=1
            elif not p[0] and edge.startswith(':'):
                p[3]+=float(x.get('speed'))<.1
        peak=max(peak,occ)
        s.clear()
    record.update({a+'_peak_stopped':v for a,v in peaks.items()})
    record['island_peak']=peak
    for d in ['down','up']:
        g=[v for k,v in people.items() if k.startswith(d)]
        assert len(g)==60 and all(x[0]==([':U_c0',':D_c0'] if d=='down' else [':D_c0',':U_c0']) for x in g)
        for i,k in enumerate(['stop','elapsed','start'],1):
            record[d+'_'+k]=mean(x[i]/5 for x in g)
        record[d+'_zero_pct']=100*mean(x[1]==0 for x in g)
        record[d+'_40_pct']=100*mean(x[1]>=200 for x in g)
    return record

events=[]
if __name__=='__main__':
    cases=['S0','CB','BA','AC']
    for c in cases: build(c)
    rows=[]
    for seed in range(42,42+int(sys.argv[1] if len(sys.argv)>1 else 10)):
        demand(seed)
        with ThreadPoolExecutor(4) as pool:
            rows.extend(pool.map(lambda c:run(c,seed),cases))
        print(seed,flush=True)
    with open(out/'events.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=sorted({k for e in events for k in e}),lineterminator='\n')
        writer.writeheader()
        writer.writerows(events)
    with open(out/'results.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    for c in cases:
        print(c,{k:round(mean(x[k] for x in rows if x['case']==c),2) for k in rows[0] if k!='case'})
