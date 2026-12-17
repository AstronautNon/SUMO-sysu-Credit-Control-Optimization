"""Draw the M2/M3 phase-logic diagrams for the J2 phase-decoupling idea."""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.font_manager import FontProperties

ROOT = Path(__file__).resolve().parent
FONT = FontProperties(fname="/Library/Fonts/Arial Unicode.ttf")
plt.rcParams["font.family"] = "Arial Unicode MS"

GREEN = "#2f7d5c"
OFF = "#edf0ed"
INK = "#1d2420"
MUTED = "#626b66"
AMBER = "#c67c2b"


def panel(ax, title, subtitle, heads, rows, both_green):
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(0, 97, title, fontsize=19, fontweight="bold", color=INK, va="top")
    ax.text(0, 89.5, subtitle, fontsize=11.5, color=MUTED, va="top")

    # legend
    lx = 74
    ax.add_patch(Rectangle((lx, 96), 2.1, 2.8, facecolor=GREEN, edgecolor="none"))
    ax.text(lx + 3, 97.4, "放行", fontsize=10.5, color=INK, va="center")
    ax.add_patch(Rectangle((lx + 10, 96), 2.1, 2.8, facecolor=OFF, edgecolor="#c5cdc7", lw=0.8))
    ax.text(lx + 13, 97.4, "不放行", fontsize=10.5, color=INK, va="center")

    x0, x1 = 24, 99.5
    n = len(heads)
    cw = (x1 - x0) / n
    ytop = 80
    hh = 9.5
    for i, (code, text) in enumerate(heads):
        cx = x0 + i * cw
        ax.text(cx + cw / 2, ytop + 3.5, code, ha="center", va="center",
                fontsize=12, fontweight="bold", color=INK)
        ax.text(cx + cw / 2, ytop - 2.7, text, ha="center", va="center",
                fontsize=9.7, color=INK)
        if i in both_green:
            ax.add_patch(Rectangle((cx - .4, ytop - 8.2), cw - .8, 14.7,
                                   fill=False, edgecolor=AMBER, lw=2.4))
    ax.text(0, ytop, "流量（辆/h）", fontsize=10.5, color=MUTED, va="center")

    y = ytop - 12
    rh = 5.9
    for j, (label, flow, vals, ped) in enumerate(rows):
        yy = y - j * rh
        ax.text(0, yy - rh / 2 + .4, label, fontsize=11.4, color=INK, va="center")
        ax.text(16.3, yy - rh / 2 + .4, flow, fontsize=10.5, color=MUTED,
                va="center", ha="right")
        for i, v in enumerate(vals):
            cx = x0 + i * cw
            ax.add_patch(Rectangle((cx + .5, yy - rh + .9), cw - 1.0, rh - .9,
                                   facecolor=GREEN if v else OFF,
                                   edgecolor="#c5cdc7" if not v else GREEN, lw=.7))
        # thin divider between vehicle and pedestrian rows
        if ped and not rows[j - 1][3]:
            ax.plot([0, 99.5], [yy + .15, yy + .15], color="#97a49c", lw=1.1)

    note = "注：逻辑图，黄灯与 3 s 清空按各阶段另加；橙色框内上下段可同时绿。"
    ax.text(0, y - len(rows) * rh - 2.8, note, fontsize=9.5, color=MUTED, va="center")
    ax.text(0, y - len(rows) * rh - 6.2,
            "B 提前掉头 48 辆/h 在横道上游，不受信号相位影响，未列入。",
            fontsize=9.5, color=MUTED, va="center")


M2_HEADS = [
    ("P1", "C左 + C右"), ("P2", "C左"), ("P3", "B直 + B左"),
    ("P4", "A右"), ("P5", "A直 + A右"),
]
M2_ROWS = [
    ("C→A 左转", "93", [1, 1, 0, 0, 0], False),
    ("C→B 右转", "47", [1, 0, 0, 0, 0], False),
    ("C 掉头", "18", [1, 1, 0, 0, 0], False),
    ("B→A 直行", "166", [0, 0, 1, 0, 0], False),
    ("B→C 左转", "176", [0, 0, 1, 0, 0], False),
    ("A→B 直行", "223", [0, 0, 0, 0, 1], False),
    ("A→C 右转", "39", [0, 0, 0, 1, 1], False),
    ("A 掉头", "11", [0, 0, 0, 1, 1], False),
    ("J2 上段", "", [1, 1, 0, 1, 1], True),
    ("J2 下段", "", [0, 1, 1, 1, 0], True),
]
M3_HEADS = [
    ("P1", "C左 + C右"), ("P2", "C左 + A右"),
    ("P3", "B直 + B左"), ("P4", "A直 + A右"),
]
M3_ROWS = [
    ("C→A 左转", "93", [1, 1, 0, 0], False),
    ("C→B 右转", "47", [1, 0, 0, 0], False),
    ("C 掉头", "18", [1, 1, 0, 0], False),
    ("B→A 直行", "166", [0, 0, 1, 0], False),
    ("B→C 左转", "176", [0, 0, 1, 0], False),
    ("A→B 直行", "223", [0, 0, 0, 1], False),
    ("A→C 右转", "39", [0, 1, 0, 1], False),
    ("A 掉头", "11", [0, 0, 0, 1], False),
    ("J2 上段", "", [1, 1, 0, 1], True),
    ("J2 下段", "", [0, 1, 1, 0], True),
]


fig = plt.figure(figsize=(15.5, 15.8), dpi=170)
ax1 = fig.add_axes([0.03, 0.50, 0.94, 0.41])
ax2 = fig.add_axes([0.03, 0.02, 0.94, 0.41])
panel(ax1,
      "M2 · 五阶段：C 右转提前结束，A 直行延迟开启",
      "从 P1 向右循环。阶段间还要插入各转向的黄灯与 3 s 清空时间。",
      M2_HEADS, M2_ROWS, {1, 3})
panel(ax2,
      "M3 · 四阶段：把 C 左转与 A 右转放进同一相位",
      "从 P1 向右循环。P2 是新增的相容机动车组合，也是双向行人同时绿窗。",
      M3_HEADS, M3_ROWS, {1})

fig.text(0.03, 0.985,
         "J2 机动车相位解耦 · 逻辑相位图（不含黄灯、清空时间与时长）",
         fontsize=23, fontweight="bold", color=INK, va="top")
fig.text(0.03, 0.958,
         "冲突依据：upload/T.net.xml 的 junction request foes；放行逻辑不代表最终定秒。",
         fontsize=11.5, color=MUTED, va="top")

fig.savefig(ROOT / "相位解耦_相位逻辑图.png", facecolor="white",
            bbox_inches="tight", pad_inches=0.25)
print("saved", ROOT / "相位解耦_相位逻辑图.png")
