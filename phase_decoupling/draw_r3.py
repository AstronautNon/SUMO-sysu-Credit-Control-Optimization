"""Draw R3: a three-phase regroup that keeps the 100 s cycle."""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parent
plt.rcParams["font.family"] = "Arial Unicode MS"

GREEN = "#2f7d5c"
OFF = "#edf0ed"
INK = "#1d2420"
MUTED = "#626b66"
AMBER = "#c67c2b"

HEADS = [
    ("P1 · 20 s", "C左 + C掉头"),
    ("P2 · 32 s", "B直 + B左 + A右 + A掉头"),
    ("P3 · 30 s", "A直 + C右"),
]
ROWS = [
    ("C→A 左转", "93", [1, 0, 0], False),
    ("C→B 右转", "47", [0, 0, 1], False),
    ("C 掉头", "18", [1, 0, 0], False),
    ("B→A 直行", "166", [0, 1, 0], False),
    ("B→C 左转", "176", [0, 1, 0], False),
    ("A→B 直行", "223", [0, 0, 1], False),
    ("A→C 右转", "39", [0, 1, 0], False),
    ("A 掉头", "11", [0, 1, 0], False),
    ("J2 上段", "", [1, 0, 1], True),
    ("J2 下段", "", [1, 1, 0], True),
]

fig = plt.figure(figsize=(15.5, 11.7), dpi=170)
ax = fig.add_axes([0.03, 0.02, 0.94, 0.83])
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")

ax.text(0, 98, "R3 · 三相位重排：保持 100 s，不新增阶段",
        fontsize=21, fontweight="bold", color=INK, va="top")
ax.text(0, 92, "只重新分组机动车流；各段仍接 3 s 黄灯 + 3 s 全红。",
        fontsize=11.5, color=MUTED, va="top")

lx = 74
ax.add_patch(Rectangle((lx, 96), 2.1, 2.8, facecolor=GREEN, edgecolor="none"))
ax.text(lx + 3, 97.4, "放行", fontsize=10.5, color=INK, va="center")
ax.add_patch(Rectangle((lx + 10, 96), 2.1, 2.8, facecolor=OFF, edgecolor="#c5cdc7", lw=.8))
ax.text(lx + 13, 97.4, "不放行", fontsize=10.5, color=INK, va="center")

x0, x1 = 24, 99.5
n = len(HEADS)
cw = (x1 - x0) / n
ytop = 82
for i, (code, text) in enumerate(HEADS):
    cx = x0 + i * cw
    ax.text(cx + cw / 2, ytop + 3.5, code, ha="center", va="center",
            fontsize=12, color=INK)
    ax.text(cx + cw / 2, ytop - 2.7, text, ha="center", va="center",
            fontsize=10.2, color=INK)
    if i == 0:
        ax.add_patch(Rectangle((cx - .4, ytop - 8.2), cw - .8, 14.7,
                               fill=False, edgecolor=AMBER, lw=2.4))
ax.text(0, ytop, "流量（辆/h）", fontsize=10.5, color=MUTED, va="center")

y = ytop - 12
rh = 6.3
for j, (label, flow, vals, ped) in enumerate(ROWS):
    yy = y - j * rh
    ax.text(0, yy - rh / 2 + .4, label, fontsize=11.4, color=INK, va="center")
    ax.text(16.3, yy - rh / 2 + .4, flow, fontsize=10.5, color=MUTED,
            va="center", ha="right")
    for i, v in enumerate(vals):
        cx = x0 + i * cw
        ax.add_patch(Rectangle((cx + .5, yy - rh + .9), cw - 1.0, rh - .9,
                               facecolor=GREEN if v else OFF,
                               edgecolor="#c5cdc7" if not v else GREEN, lw=.7))
    if ped and not ROWS[j - 1][3]:
        ax.plot([0, 99.5], [yy + .15, yy + .15], color="#97a49c", lw=1.1)

ax.text(0, y - len(ROWS) * rh - 2.8,
        "橙色框内上下段同时绿；下段绿窗由原来的 26–61 s 变为 0–61 s，上段仍为 64–100 s 与 0–23 s。",
        fontsize=9.7, color=MUTED, va="center")
ax.text(0, y - len(ROWS) * rh - 6.2,
        "B 提前掉头 48 辆/h 在横道上游，不受信号相位影响，未列入。",
        fontsize=9.7, color=MUTED, va="center")
ax.text(0, y - len(ROWS) * rh - 9.6,
        "修订版：种子 42–51，10 轮；双向连续率 49.42%，较低方向 40.50%，车均时间损失 27.77 s，0 碰撞、0 传送。",
        fontsize=9.7, color=MUTED, va="center")

fig.savefig(ROOT / "相位解耦_R3三相位重排.png", facecolor="white",
            bbox_inches="tight", pad_inches=0.25)
print("saved", ROOT / "相位解耦_R3三相位重排.png")
