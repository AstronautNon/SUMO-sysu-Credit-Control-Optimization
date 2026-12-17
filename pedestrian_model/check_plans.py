"""Compare island elapsed time using the paired SUMO runs."""
import csv
from pathlib import Path
from statistics import mean
from collections import defaultdict
from xml.etree import ElementTree as ET
import json

root = Path(__file__).resolve().parents[1]
def read(name):
    with (root/name).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

cfg = json.loads((root/'pedestrian_model/parameters.json').read_text(encoding='utf-8'))
people = ET.parse(root/'upload/T.rou.xml').findall('person')
assert len(people) == 120 and cfg['persons_per_direction'] == 60
for d, edges in cfg['directions'].items():
    group = [p for p in people if p.get('id').startswith(d+'_')]
    assert sorted(int(float(p.get('depart'))//60) for p in group) == list(range(60))
    assert all(p.find('walk').get('edges') == edges and
               float(p.find('walk').get('speed')) == cfg['speed_m_s'] == 1.3 for p in group)
obs = read('pedestrian_model/observed_sunday_dwell.csv')
assert len(obs) == 30
groups = defaultdict(dict)
for folder in ('allred','duration'):
    for row in read(folder+'/results.csv'):
        key, seed = row.pop('case'), int(row.pop('seed'))
        assert seed not in groups[key]
        groups[key][seed] = {k:float(v) for k,v in row.items()}
assert groups['AC'] == groups['AC20']
lines = ['# J2 岛上经过时间与现场样本','',
'从第一段横道走到安全岛，直到进入第二段横道，期间包含岛内行走和停步。连续率仍按岛上零停步计算。','',
'|方案|上往下经过秒|下往上经过秒|双向经过秒|双向停步秒|连续率|车均损失秒|累计碰撞|',
'|---|---:|---:|---:|---:|---:|---:|---:|']
for key in ('S0','CB','BA','AC20','AC15','AC25'):
    runs = groups[key]
    assert sorted(runs) == list(range(42,52))
    def avg(k):
        return mean(r[k] for r in runs.values())
    def both(k):
        return (avg('down_'+k)+avg('up_'+k))/2
    lines.append(f"|{key}|{avg('down_elapsed'):.2f}|{avg('up_elapsed'):.2f}|{both('elapsed'):.2f}|{both('stop'):.2f}|{both('zero_pct'):.2f}%|{avg('all_timeLoss'):.2f}|{sum(r['collisions'] for r in runs.values()):g}|")
    if key == 'S0':
        base = both('elapsed')
sun = mean(float(r['island_dwell_s']) for r in obs)
lines += ['',f'现状 S0 双向等权均值为 {base:.2f} 秒。1 号周五 30 人均值约 26.57 秒（沿用调查汇总），9 号周日 30 人均值为 {sun:.2f} 秒（按 CSV 重算）。模型与两组样本的差值分别约为 {base-26.57:+.2f} 秒和 {base-sun:+.2f} 秒。两日样本方向构成与抽样规则待核，均值接近也不能证明分方向结果已校准。','',
'沿用双向各 60 人/h、1.3 m/s 和每分钟随机生成一人的设定。复用两组 results.csv 中种子 42–51 的配对结果，AC 与 AC20 逐轮一致，仅列一次。执行 python3 pedestrian_model/check_plans.py 可重建本表。调整运行参数后须先重跑两组试验。']
(root/'pedestrian_model/plans.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines[5:13]))
