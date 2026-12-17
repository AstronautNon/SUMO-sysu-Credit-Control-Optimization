"""Write the summary tables for the 123 s all-pedestrian experiment."""
from pathlib import Path
from statistics import mean
import csv

root=Path(__file__).resolve().parent/'allred_over100s'
with (root/'results.csv').open() as f:
    rows=list(csv.DictReader(f))
cases=['S0','CB','BA','AC']
CYCLE={'S0':100,'CB':123,'BA':123,'AC':123}
groups={c:[r for r in rows if r['case']==c] for c in cases}
assert all(len(g)==10 for g in groups.values())
assert all([r['seed'] for r in groups[c]]==[str(s) for s in range(42,52)] for c in cases)

def m(g,k):return mean(float(r[k]) for r in g)
def both(g,k):return (m(g,'down_'+k)+m(g,'up_'+k))/2

lines=['# 123 秒全红共同放行对照','',
'S0 为周期 100 s 的现状；CB/BA/AC 为周期 123 s 的插入方案：S0 的机动车绿灯与黄灯、全红全部不变，另加 20 s 全行人绿和 3 s 全红。',
'各组使用相同的到达样本（种子 42–51，每轮 821 辆车、120 名 J2 行人），表内为 10 轮均值；时间单位为秒，跨周期以起点 0 计。双向连续率与停步按方向等权。','',
'|方案|周期 s|上→下连续率|下→上连续率|双向连续率|较低方向连续率|上→下岛上停步|下→上岛上停步|双向岛上停步|双向起点停步|双向合计停步|岛上停步至少 40 秒|',
'|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for c in cases:
    g=groups[c]
    lines.append(f"|{c}|{CYCLE[c]}|{m(g,'down_zero_pct'):.2f}%|{m(g,'up_zero_pct'):.2f}%|{both(g,'zero_pct'):.2f}%|{min(m(g,'down_zero_pct'),m(g,'up_zero_pct')):.2f}%|{m(g,'down_stop'):.2f}|{m(g,'up_stop'):.2f}|{both(g,'stop'):.2f}|{both(g,'start'):.2f}|{both(g,'start')+both(g,'stop'):.2f}|{both(g,'40_pct'):.1f}%|")
lines+=['','|方案|上→下经过时间|下→上经过时间|双向经过时间|车均停车等待|车均时间损失|停车车辆占比|',
'|---|---:|---:|---:|---:|---:|---:|']
for c in cases:
    g=groups[c]
    lines.append(f"|{c}|{m(g,'down_elapsed'):.2f}|{m(g,'up_elapsed'):.2f}|{both(g,'elapsed'):.2f}|{m(g,'all_waitingTime'):.2f}|{m(g,'all_timeLoss'):.2f}|{m(g,'stop_pct'):.2f}%|")
lines+=['','|方案|A 车均时间损失|B 车均时间损失|C 车均时间损失|A 峰值辆|B 峰值辆|C 峰值辆|岛上峰值人数均值|累计碰撞|累计传送|',
'|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for c in cases:
    g=groups[c]
    lines.append(f"|{c}|{m(g,'A_timeLoss'):.2f}|{m(g,'B_timeLoss'):.2f}|{m(g,'C_timeLoss'):.2f}|{m(g,'A_peak_stopped'):.1f}|{m(g,'B_peak_stopped'):.1f}|{m(g,'C_peak_stopped'):.1f}|{m(g,'island_peak'):.1f}|{sum(int(r['collisions']) for r in g)}|{sum(int(r['teleports']) for r in g)}|")
lines+=['','峰值为每轮各进口同时停步车辆数最大值，再跨轮取均值。B 含掉头开口上游。车均时间损失为全行程 timeLoss，不能直接当作交叉口控制延误或服务水平。']
(root/'summary.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print('wrote',root/'summary.md')
