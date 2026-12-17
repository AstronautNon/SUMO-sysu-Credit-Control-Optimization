# C/B/A 绿灯时长缩减为 20 秒

本实验将 C、B、A 机动车绿灯分别缩短为 20 秒，保留原有三段式相位中的各 3 秒黄灯和 3 秒全红。行人绿灯保留原有状态对应关系：上段跟随 C/A 机动车绿段，下段跟随 B 机动车绿段。周期由原来的 100 秒缩短为 78 秒。

- 网络：[C20.net.xml](C20.net.xml)
- SUMO 配置：[C20.sumocfg](C20.sumocfg)
- 逐轮结果：[results.csv](results.csv)
- 碰撞事件：[events.csv](events.csv)

运行方式：

```sh
python3 cycle_reduction.py
```

默认运行种子 42–51。运行单个种子可使用：

```sh
python3 cycle_reduction.py 1
```

输出字段结构与 `allred/results.csv` 相同，包括车辆等待时间、各进口时间损失、行人岛上等待和连续率指标。
