# DS-EXP-001｜Milvus 基准测试方法

本目录保存 2026-11-14 本轮实验的脚本、原始结果与图表。数据为随机归一化向量，仅用于展示测试方法与索引行为。

## 环境

- Windows 10
- Python 3.11.18
- PyMilvus 3.0.2
- Milvus Lite 3.2.2
- NumPy 2.4.6

## 复现

在隔离的 Python 环境中安装对应依赖，并为本实验指定独立、可写的数据库路径。不要使用已有业务数据库。

```bash
python benchmark_methodology.py
python plot_results.py
```

可通过 `MILVUS_BENCHMARK_URI` 指定 Milvus Lite 数据库位置；脚本默认在当前目录创建 `milvus_methodology.db`。脚本会重建并最后清理本次专用集合。

`methodology_results.json` 保留环境、方法、每次查询延迟、各轮指标、召回与并发结果。100 次样本的 P99 仅作探索性观察；本地 Milvus Lite 结果不代表其他部署形态的生产性能。
