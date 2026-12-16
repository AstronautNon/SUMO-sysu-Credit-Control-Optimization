from pathlib import Path
import xml.etree.ElementTree as E,statistics as st,csv,collections as co,os
os.chdir(Path(__file__).parent)
tr=E.parse('work/trips.xml')
cars=tr.findall('tripinfo')
assert len(cars)==821 and len(tr.findall('personinfo'))==120
assert not E.parse('work/collisions.xml').findall('collision')
for a in 'ABC':
 v=[x for x in cars if x.get('id')[0]==a]
 print(a,len(v),*[round(st.mean(float(x.get(k)) for x in v),2) for k in ['waitingTime','timeLoss']])
for tl in E.parse('upload/T.net.xml').findall('tlLogic'):
 s=''.join(x.get('state')[-1]*int(x.get('duration')) for x in tl)
 assert len(s)==100
 if tl.get('id')=='U':assert s=='G'*23+'r'*41+'G'*36
 if tl.get('id')=='D':assert s=='r'*26+'G'*35+'r'*39
p={};stops=co.defaultdict(set)
for _,step in E.iterparse('work/trace.xml'):
 if step.tag!='timestep':continue
 t=float(step.get('time'))
 for v in step.findall('vehicle'):
  if float(v.get('speed'))<.1:stops[v.get('lane').split('_')[0]].add(v.get('id'))
 for v in step.findall('person'):
  k=v.get('id');e=v.get('edge')
  rec=p.setdefault(k,[[],0,0,None,None])
  path=rec[0]
  if e in [':U_c0',':D_c0']:
   if e not in path:path.append(e)
   if len(path)==2 and rec[4]==None:rec[4]=t
  elif len(path)==1:
   if rec[3]==None:rec[3]=t
   if float(v.get('speed'))<.1:rec[2]+=1
  elif not path and e.startswith(':') and float(v.get('speed'))<.1:rec[1]+=1
 step.clear()
print({a:len(s) for a,s in stops.items()})
assert len(p)==120
with open('work/pedestrians.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['测试编号','方向','起点连接区停步秒','到岛秒','入第二段秒','岛上经过秒','岛上停步秒'])
 for d in ['down','up']:
  a=[]
  for k,(path,b,m,t,u) in p.items():
   if not k.startswith(d):continue
   assert path==([':U_c0',':D_c0'] if d=='down' else [':D_c0',':U_c0'])
   w.writerow([k,'上往下' if d=='down' else '下往上',b/5,t,u,round(u-t,1),m/5])
   a.append([b/5,u-t,m/5,int(m==0)])
  print(d,len(a),[round(st.mean(x),4) for x in zip(*a)])
for tl in E.parse('upload/T.net.xml').findall('tlLogic'):
 j=tl.get('id')
 for i in E.parse('upload/T.net.xml').findall(f"connection[@tl='{j}']"):
  src=i.get('from')
  if src not in ['Ain','Bin','Cin']:continue
  x=''.join(v.get('state')[int(i.get('linkIndex'))]*int(v.get('duration')) for v in tl)
  start,dur={'Ain':(64,30),'Bin':(26,32),'Cin':(0,20)}[src]
  assert x=='r'*start+'G'*dur+'yyy'+'r'*(97-start-dur)
u=co.defaultdict(set)
for _,v in E.iterparse('work/trace.xml'):
 if v.tag=='vehicle' and v.get('id').startswith('BB_'):
  u[v.get('id')].add(v.get('lane').rsplit('_',1)[0])
 v.clear()
assert len(u)==48 and all({'Bpre','Bpost'}<=s and all(i.startswith(':Turn_') or i in ('Bpre','Bpost') for i in s) for s in u.values())
print('48 B U-turn trajectories verified')
net=E.parse('upload/T.net.xml')
assert {t.get('id') for t in net.findall('tlLogic')}=={'T','U','D'}
assert [x.get('to') for x in net.findall("connection[@tl='D']")]==[':D_c0']
assert not any(x.get('tl') for x in net.findall('connection') if x.get('from') in ('Bstop','Bexit'))
