from pathlib import Path
import json
import os,subprocess as sp,xml.etree.ElementTree as E,random,csv,statistics as st,collections as co
os.chdir(Path(__file__).parent)
Path("work").mkdir(exist_ok=True)
Path("upload").mkdir(exist_ok=True)
def add(root,tag,**kw):return E.SubElement(root,tag,{k:str(v) for k,v in kw.items()})
def save(root,path):
 E.indent(root);E.ElementTree(root).write(path,encoding='utf-8')
n,e,c=[E.Element(k) for k in ['nodes','edges','connections']]
for i,x,y in [('A',-180,0),('B',180,0),('Turn',57,0),('C',0,-180),('T',0,0),('U',36,10.8),('D',36,-9.05),('N',36,37),('S',36,-36)]:
 add(n,'node',id=i,x=x,y=y,type='traffic_light' if i in 'TUD' else 'priority')
for i,a,b,k,shape in [('Ain','A','T',5,'-180,-10.8 0,-10.8'),('Aout','T','A',4,'0,9.05 -180,9.05'),('Cin','C','T',4,'8,-180 8,0'),('Cout','T','C',3,'-6.25,0 -6.25,-180'),('Bpre','B','Turn',5,'180,10.8 57,10.8'),('Bin','Turn','U',5,'57,10.8 36,10.8'),('Bstop','U','T',5,'36,10.8 0,10.8'),('Bexit','T','D',4,'0,-9.05 36,-9.05'),('Bout','D','Turn',4,'36,-9.05 57,-9.05'),('Bpost','Turn','B',4,'57,-9.05 180,-9.05')]:
 add(e,'edge',**{'id':i,'from':a,'to':b,'numLanes':k,'shape':shape,'spreadType':'center','width':3.5,'speed':13.89,'disallow':'pedestrian'})
for i,a,b in [('north','N','U'),('island','U','D'),('south','D','S')]:
 add(e,'edge',**{'id':i,'from':a,'to':b,'allow':'pedestrian','width':5,'spreadType':'center'})
for a,b,pairs in [('Ain','Bexit','11 22'),('Ain','Cout','00'),('Ain','Aout','43'),('Bstop','Aout','10 21 32'),('Bstop','Cout','31 42'),('Bpre','Bpost','43'),('Bpre','Bin','00 11 22 33 34'),('Bout','Bpost','00 11 22 33'),('Cin','Aout','22 33'),('Cin','Bexit','00'),('Cin','Cout','32'),('Bin','Bstop','00 11 22 33 44'),('Bexit','Bout','00 11 22 33')]:
 for i,j in pairs.split():add(c,'connection',**{'from':a,'to':b,'fromLane':i,'toLane':j})
for link in c:
 if link.get('from') == 'Bstop':link.set('uncontrolled','true')
for node,edges in [('U','Bin'),('D','Bout')]:add(c,'crossing',node=node,edges=edges,width=5)
for root,f in [(n,'nod'),(e,'edg'),(c,'con')]:save(root,'work/t.'+f+'.xml')
sp.run(['netconvert','-n','work/t.nod.xml','-e','work/t.edg.xml','-x','work/t.con.xml','-o','work/raw.xml','--no-turnarounds','false'],check=True)
net=E.parse('work/raw.xml').getroot()
for link in net.findall("connection[@tl='D']"):
 if link.get('from')=='Bexit':
  del link.attrib['tl'],link.attrib['linkIndex']
  link.attrib.update(uncontrolled='1',state='m')
 else:link.set('linkIndex','0')
for tl in net.findall('tlLogic'):
 j=tl.get('id')
 links=sorted(net.findall(f"connection[@tl='{j}']"),key=lambda x:int(x.get('linkIndex')))
 for p in list(tl):tl.remove(p)
 for t,end in [(0,20),(20,23),(23,26),(26,58),(58,61),(61,64),(64,94),(94,97),(97,100)]:
  def light(x):
   a=x.get('from')[0]
   if a==':':return 'G' if (t<23 or t>=64 if j=='U' else 26<=t<61) else 'r'
   start,dur={'C':(0,20),'B':(26,32),'A':(64,30)}[a]
   return 'G' if start<=t<start+dur else 'y' if t==start+dur else 'r'
  add(tl,'phase',duration=end-t,state=''.join(map(light,links)))
for lane in net.iter('lane'):lane.attrib.pop('outlineShape',None)
save(net,'upload/T.net.xml')
rng=random.Random(42)
pedestrian_parameters=json.loads(Path("pedestrian_model/parameters.json").read_text(encoding="utf-8"))
assert pedestrian_parameters["generation_duration_s"] == pedestrian_parameters["persons_per_direction"] * pedestrian_parameters["arrival_bin_s"]
r=E.Element('routes')
add(r,'vType',id='walk',vClass='pedestrian',maxSpeed=pedestrian_parameters['speed_m_s'],speedFactor=1,speedDev=0)
add(r,'vType',id='car',vClass='passenger',length=5,minGap=2.5)
events=[]
with open('demand.csv', encoding='utf-8-sig') as f:
 rows=list(csv.reader(f))[1:]
 assert len(rows)==36
 for a,dests in [('A','B-CA'),('B','AC-B'),('C','-ABC')]:
  total=co.Counter()
  data=[row for row in rows if row[0]==a]
  assert len(data)==12
  for i,row in enumerate(data):
   n,*v,skip,used=map(int,row[2:])
   assert row[1]=='17:%02d'%(5*i) and sum(v)==n and min(v)>=0
   assert skip==v[dests.index('-')] and n-skip==used
   for k,(dest,count) in enumerate(zip(dests,v)):
    total[dest]+=count
    if dest=='-':continue
    for m in range(count):
     lane=str(rng.choice([[1,2,3],[3,3],[],[4]][k])) if a=='B' else 'best'
     el=E.Element('vehicle',id=f'{a}{dest}_{i}_{m}',type='car',departLane=lane,departSpeed='max')
     add(el,'route',edges='Bpre Bpost' if a==dest=='B' else ('Bpre Bin Bstop' if a=='B' else a+'in')+' '+('Bexit Bout Bpost' if dest=='B' else dest+'out'))
     events.append((i*300+rng.randrange(1500)/5,el))
  print(a,total)
for d,edges in pedestrian_parameters['directions'].items():
 for i in range(pedestrian_parameters["persons_per_direction"]):
  el=E.Element('person',id=f'{d}_{i}',type='walk',departPos='0' if d=='down' else '-0.1')
  add(el,'walk',edges=edges,speed=pedestrian_parameters['speed_m_s'])
  events.append((i*pedestrian_parameters["arrival_bin_s"]+rng.randrange(pedestrian_parameters["arrival_bin_s"]*5)/5,el))
for t,el in sorted(events,key=lambda v:v[0]):
 el.set('depart',str(t));r.append(el)
save(r,'upload/T.rou.xml')
Path('upload/T.sumocfg').write_text('''<configuration>
<input><net-file value="T.net.xml"/><route-files value="T.rou.xml"/></input>
<time><step-length value="0.2"/><end value="4200"/></time>
<processing><time-to-teleport value="-1"/></processing>
<random_number><seed value="42"/></random_number>
</configuration>''')
