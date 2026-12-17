# 公常路 × 尖岭路 · J2 安全岛双向过街仿真

SUMO 现状基线，用于比较后续行人信号配时方案。模型采用周五 17:00–18:00 机动车分时统计，行人为合成探测样本，结果尚未校准。

## 信控优化研究

[M1、M2、M3 与 R3 配对比较](phase_decoupling/README.md)已完成。三种新增相序均通过碰撞和传送筛查。当前配时下，M2 的两个方向最接近，R3 的较低方向连续率最高。

[20 秒放行位置评价](allred/evaluation.md) · [A→C 放行时长比较（15、20、25 秒）](duration/README.md) · [123 秒周期对照](allred_over100s/evaluation.md) · [五维评价汇总](five_dimensions.md) · [机动车相位解耦与 R3 正式评价](phase_decoupling/README.md)

**R3 三相位重排**已完成十轮配对仿真。双向连续率从 12.00% 提高至 49.42%，车均时间损失基本持平。下载完整仓库后用 SUMO-GUI 打开 [R3.sumocfg](phase_decoupling/R3.sumocfg)。

1. **延长全红，集中放行 20 秒**（100 s 周期，压缩机动车绿灯）。已比较三个插入位置，当前只验证 J2。机动车全红 3 秒，前后均绿的行人灯保持绿灯。优先 A→C，B→A 为对照，C→B 检出 4 次模拟人车碰撞。
2. **新增两个协调放行窗口**。拟比较 10+10、8+12、12+8 秒，并单独控制过渡时间成本。尚未仿真。

[方案、清空风险和复现方法](allred/README.md) · [对照结果](allred/summary.md) · [逐轮数据](allred/results.csv)

### 123 秒周期对照（不压缩机动车绿灯）

允许周期超过 100 s 后，保留 S0 的 C/B/A 绿灯 20/32/30 不变，在三个位置之一插入 20 s 全红共同放行（J2 双向绿）和 3 s 全红，周期变 123 s。CB 仍检出 3 次模拟人车碰撞；无碰撞的 BA、AC 中 AC 综合最好（双向连续率 43.67%、岛上停步 8.70 s、车均时间损失 39.75 s）。三组均不及原来 100 s 压缩绿灯的 allred 同位置组。见 [说明](allred_over100s/README.md) · [评价](allred_over100s/evaluation.md) · [10 轮均值](allred_over100s/summary.md)。

### 三相位绿灯均为 20 秒（78 s）

C/B/A 机动车绿灯都取 20 s，仍各接 3 s 黄灯 + 3 s 全红，周期 78 s。10 轮：双向连续率 19.75%（S0 12.00%）、较低方向 19.17%、岛上经过时间 17.21 s、车均时间损失 24.34 s（S0 28.12 s）、A/B/C 峰值 8.9/12.0/6.2 辆，0 碰撞、0 传送。见 [说明](cycle_reduction/README.md) · [逐轮结果](cycle_reduction/results.csv)。

### 五维评价

按“行人 3 项 + 机动车 2 项”统一汇总，碰撞与传送作为准入门槛；见 [五维评价汇总](five_dimensions.md) 与 [CSV](five_dimensions.csv)。

### 机动车相位解耦（设计稿）

按 `upload/T.net.xml` 的 junction request foes 校核了 M1/M2/M3 的相位逻辑，并补充一个保持 100 s、不增阶段的三相位重排 R3。见 [相位逻辑图与冲突校核](phase_decoupling/README.md)。修订版 R3 将 A 右转移至 P2。A、C 横道仅核查分段放行窗口，尚未模拟其行人。

## 直接看仿真

1. 在 GitHub 点击 **Code → Download ZIP**，解压整个文件夹。
2. 打开 SUMO-GUI，选择 **File → Open Simulation**，打开 [upload/T.sumocfg](upload/T.sumocfg)。请让同目录的两个 XML 文件保持原名。
3. Delay 设为 40–100 ms，按播放键，放大右侧横道。B 口掉头开口位于斑马线上游。使用校内平台时，只上传 upload 中三个文件到同一目录。

已验证 SUMO 1.29.0。校内 1.20.0 尚未验证。观看动画无需 Python。

## 复跑与建模

使用 Python 3.10+ 标准库，将 sumo 和 netconvert 加入 PATH。在仓库根目录运行以下命令，Windows 可将 python3 换成 py。

```sh
python3 run.py
```

run.py 运行当前配置并调用 verify.py。输出 work/pedestrians.csv、车辆行程、碰撞记录及逐帧轨迹。再次运行会覆盖 work 内结果。基线检查包括 821 辆车、120 名行人、48 辆提前掉头车的轨迹以及灯色时序。

如需从 [分时需求](demand.csv) 重建，执行以下命令。这会覆盖 upload 中三个文件。无需原始调查表。

```sh
python3 build.py
python3 run.py
```

建网时 Bexit_3 无直接上游连接的提示是已知限制。详见[现状说明](现状说明.md)。

## 协作约定

- 标签 v1.0.0 固定现状。新方案从 main 新建分支，例如 git switch -c optimize/j2-offset。
- 调整 build.py 时同步提交生成文件。改变时序时同步更新对应断言，保留车辆数、路径和碰撞检查。
- 用同一需求和随机种子对照，汇报双向连续率、岛上停步、起点等待及车辆延误。记录假设和 SUMO 版本。
- 有写权限的成员推送分支并发起 Pull Request。其他成员可先 Fork 再提交。请勿提交原始录像、个人信息或本地运行环境。

行人默认参数及新增实测停留样本见 [行人模型说明](pedestrian_model/README.md)。本次整理未更改运行参数，尚未完成实测校准。
