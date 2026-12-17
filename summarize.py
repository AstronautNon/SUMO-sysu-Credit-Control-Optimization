"""Summarize paired simulations; all times are seconds."""
from pathlib import Path
from statistics import mean
import csv
root=Path(__file__).resolve().parent/'allred'
with (root/'results.csv').open() as file:
    rows=list(csv.DictReader(file))
groups={}
for r in rows:
    groups.setdefault(r.pop('case'),[]).append({k:float(x) for k,x in r.items()})
lines=['# 20 秒共同绿灯对照','',
'各组使用相同的到达样本。方向按图面，所有时间单位为秒。表内为各轮均值。','',
'|方案|上→下连续率|下→上连续率|上→下岛上停步|下→上岛上停步|双向起点停步|双向合计停步|岛上停步至少40秒|车均停步|车均时间损失|',
'|---|---|---|---|---|---|---|---|---|---|']
for key,g in groups.items():
    assert [x['seed'] for x in g]==[x['seed'] for x in groups['S0']]
    m={k:mean(x[k] for x in g) for k in g[0]}
    def both(k):return (m['down_'+k]+m['up_'+k])/2
    lines.append(f"|{key}|{m['down_zero_pct']:.1f}%|{m['up_zero_pct']:.1f}%|{m['down_stop']:.2f}|{m['up_stop']:.2f}|{both('start'):.2f}|{both('start')+both('stop'):.2f}|{both('40_pct'):.1f}%|{m['all_waitingTime']:.2f}|{m['all_timeLoss']:.2f}|")
    print(key, 'collisions, teleports',sum(r['collisions'] for r in g),sum(r['teleports'] for r in g))
lines+=['','|方案|A 车均时间损失|B 车均时间损失|C 车均时间损失|岛上峰值人数均值|','|---|---|---|---|---|']
for key,g in groups.items():
    lines.append('|'+key+'|'+ '|'.join('%.2f'%mean(x[k] for x in g) for k in ['A_timeLoss','B_timeLoss','C_timeLoss','island_peak'])+'|')
lines+=['','|方案|双向连续率|岛上平均停步 s|停车车辆占比|A 峰值辆|B 峰值辆|C 峰值辆|累计碰撞记录|','|---|---|---|---|---|---|---|---|']
for key,g in groups.items():
    def avg(k):return mean(r[k] for r in g)
    def pair(k):return (avg('up_'+k)+avg('down_'+k))/2
    lines.append(f"|{key}|{pair('zero_pct'):.2f}%|{pair('stop'):.2f}|{avg('stop_pct'):.2f}%|{avg('A_peak_stopped'):.1f}|{avg('B_peak_stopped'):.1f}|{avg('C_peak_stopped'):.1f}|{sum(int(r['collisions']) for r in g)}|")
lines+=['','峰值为每轮各进口同时停步车辆数最大值，再跨轮取均值。B 含掉头开口上游。双向均值按人数等权。']
print(*lines,sep='\n')
(root/'summary.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
