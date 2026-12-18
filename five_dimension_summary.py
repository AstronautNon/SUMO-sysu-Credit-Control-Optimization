"""Build the five-dimension summary table from the existing paired results."""
import csv
from pathlib import Path
from statistics import mean

ROOT=Path(__file__).resolve().parent

# (display name, cycle s, source results.csv, case id)
SCHEMES=[
    ('S0',100,'allred/results.csv','S0'),
    ('allred-CB',100,'allred/results.csv','CB'),
    ('allred-BA',100,'allred/results.csv','BA'),
    ('allred-AC = AC20',100,'allred/results.csv','AC'),
    ('AC15',100,'duration/results.csv','AC15'),
    ('AC25',100,'duration/results.csv','AC25'),
    ('over100s-CB',123,'allred_over100s/results.csv','CB'),
    ('over100s-BA',123,'allred_over100s/results.csv','BA'),
    ('over100s-AC',123,'allred_over100s/results.csv','AC'),
    ('C20',78,'cycle_reduction/results.csv','C20'),
    ('R3',100,'phase_decoupling/results.csv','R3'),
    *[(m,100,'phase_decoupling/m_results.csv',m) for m in ('M1','M2','M3')],
]

def load(rel,case):
    with (ROOT/rel).open() as f:
        rows=[r for r in csv.DictReader(f) if r['case']==case]
    assert [int(r['seed']) for r in rows]==list(range(42,52)),(rel,case)
    return rows

out=[]
for name,cycle,rel,case in SCHEMES:
    rows=load(rel,case)
    m=lambda k:mean(float(r[k]) for r in rows)
    out.append(dict(
        cause=name,cycle_s=cycle,
        cont_both_pct=(m('down_zero_pct')+m('up_zero_pct'))/2,
        cont_lower_pct=min(m('down_zero_pct'),m('up_zero_pct')),
        elapsed_s=(m('down_elapsed')+m('up_elapsed'))/2,
        time_loss_s=m('all_timeLoss'),
        peak_a=m('A_peak_stopped'),peak_b=m('B_peak_stopped'),peak_c=m('C_peak_stopped'),
        collisions=sum(int(r['collisions']) for r in rows),
        teleports=sum(int(r['teleports']) for r in rows),
    ))
    out[-1]['gate']='通过' if out[-1]['collisions']==0 and out[-1]['teleports']==0 else '不通过'

lines=['# J2 信控方案五维评价汇总','',
'本表只保留五个评价维度（行人 3 项、机动车 2 项）；碰撞与传送是准入门槛，不占维度。',
'数据来自仓库六套逐轮结果，种子 42–51、10 轮配对、每轮 821 辆车与 120 名 J2 行人。表内为 10 轮均值，碰撞和传送为累计次数。','',
'|#|角度|维度|口径|方向|',
'|---|---|---|---|---|',
'|1|行人|双向连续率|上→下与下→上“岛上零停步”比例的等权平均|越高越好|',
'|2|行人|较低方向连续率|上→下、下→上两者中较低的一个|越高越好|',
'|3|行人|岛上经过时间|从第一段横道到进入第二段横道，含岛内行走与停步，双向平均|越低越好|',
'|4|机动车|车均时间损失|全部车辆 SUMO TripInfo timeLoss 的车均，秒|越低越好|',
'|5|机动车|峰值停步车辆数|A/B/C 各进口同时停步车辆数的最大峰值，10 轮平均，辆|越低越好|','',
'**准入门槛**：10 轮累计模拟人车碰撞 = 0、传送 = 0。未通过门槛的方案不进入比较。','',
'## 主表','',
'|方案|周期 s|双向连续率|较低方向连续率|岛上经过时间 s|车均时间损失 s|A/B/C 峰值停步 辆|碰撞|传送|门槛|',
'|---|---:|---:|---:|---:|---:|---:|---:|---:|---|',
]
for r in out:
    lines.append('|{cause}|{cycle_s}|{cont_both_pct:.2f}%|{cont_lower_pct:.2f}%|{elapsed_s:.2f}|{time_loss_s:.2f}|{peak_a:.1f}/{peak_b:.1f}/{peak_c:.1f}|{collisions}|{teleports}|{gate}|'.format(**r))
lines+=['',
'注：`allred-AC` 与 `AC20` 是同一批结果，只列一次。`allred-*` 为 100 s、压缩机动车绿灯、20 s 共同放行的三位置方案；`over100s-*` 为 123 s、不压缩机动车绿灯的插入方案；`AC15`/`AC25` 为 A→C 共同绿 15/25 s；`C20` 为 C/B/A 绿灯均 20 s、周期 78 s。','',
'## 读表','',
'- [M1、M2、M3 机动车续绿版](phase_decoupling/README.md)中，M2 的较低方向连续率最高（27.50%），车均时间损失也最高（32.69 秒）。M1 与 M3 行人信号相同，M3 增放 A 右转后车均损失降低约 0.65 秒。三者均未超过 R3 的五维表现。',
'- [R3 三相位重排](phase_decoupling/README.md)保留现状阶段时长，A 右转改随 P2 放行。A、C 横道只做分段窗口初筛。双向连续率 49.42%，较低方向 40.50%，车均时间损失与 S0 基本持平。较低方向连续率比 AC20 高 5.33 个百分点。',
'- **门槛**：allred-CB（4 次碰撞）与 over100s-CB（3 次碰撞）不通过，不参与比较。其余方案均为 0 碰撞、0 传送。',
'- **行人优先**：AC25 在两项连续率上最高（54.50%、40.83%），岛上经过时间最低（7.58 s）；代价是车均时间损失 35.29 s、峰值 11.8/14.6/7.5 辆。AC20 次之（50.75%、35.17%、8.53 s、34.06 s）。',
'- **机动车代价最小**：C20 五项相对 S0 均改善（双向连续率 19.75% 对 12.00%，经过时间 17.21 对 26.19 s，时间损失 24.34 对 28.12 s，峰值 8.9/12.0/6.2 对 10.4/12.5/7.3），但行人连续率远低于共同放行方案。',
'- **123 s 不压缩绿灯组**不及 100 s 压缩同位置组（如 AC：43.67% 对 50.75%，时间损失 39.75 对 34.06 s），放宽周期无收益。',
'- 未检出碰撞不等于现场清空安全；行人需求为合成样本，结论仅用于方案筛选。参数与完整指标见各实验目录的 results.csv。','']
(ROOT/'five_dimensions.md').write_text('\n'.join(lines),encoding='utf-8')

with (ROOT/'five_dimensions.csv').open('w',newline='') as f:
    cols=['cause','cycle_s','cont_both_pct','cont_lower_pct','elapsed_s','time_loss_s',
          'peak_a','peak_b','peak_c','collisions','teleports','gate']
    writer=csv.DictWriter(f,fieldnames=cols,lineterminator='\n')
    writer.writeheader()
    for r in out:
        writer.writerow({k:(round(r[k],2) if isinstance(r[k],float) else r[k]) for k in cols})
print('wrote five_dimensions.md, five_dimensions.csv')
