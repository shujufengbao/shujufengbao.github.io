from pathlib import Path
import json
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE_DIR = Path(__file__).resolve().parent
RESULTS_PATH = BASE_DIR / "methodology_results.json"
FONT_REGULAR = "C:/Windows/Fonts/msyh.ttc"
FONT_BOLD = "C:/Windows/Fonts/msyhbd.ttc"
FONT_LATIN = "C:/Windows/Fonts/segoeui.ttf"
FONT_LATIN_BOLD = "C:/Windows/Fonts/segoeuib.ttf"

BG = "#F7F6F2"
INK = "#20252B"
MUTED = "#667078"
GRID = "#DDE1E3"
WHITE = "#FFFFFF"
BLUE = "#4F7CAC"
CORAL = "#D97757"
TEAL = "#2A9D8F"
VIOLET = "#8167A9"
GOLD = "#B7862E"
PALE_BLUE = "#EAF0F6"
PALE_TEAL = "#E8F4F1"

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
        "axes.unicode_minus": False,
        "figure.facecolor": BG,
        "axes.facecolor": WHITE,
        "axes.edgecolor": GRID,
        "axes.labelcolor": INK,
        "axes.titlecolor": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "text.color": INK,
        "font.size": 13,
    }
)


def style_axis(axis):
    axis.grid(axis="y", color=GRID, linewidth=0.8, alpha=0.8)
    axis.spines["top"].set_visible(False)
    axis.spines["right"].set_visible(False)
    axis.spines["left"].set_color(GRID)
    axis.spines["bottom"].set_color(GRID)


def save_figure(fig, name):
    fig.savefig(BASE_DIR / name, dpi=100, facecolor=BG)
    plt.close(fig)
    print(f"已生成: {name}")


def matching(rows, **conditions):
    return [row for row in rows if all(row[key] == value for key, value in conditions.items())]


def range_stats(values):
    values = np.asarray(values, dtype=float)
    return values.mean(), values.min(), values.max()


def plot_scale(results):
    sizes = results["method"]["sizes"]
    x = np.arange(len(sizes))
    fig, (ax_latency, ax_recall) = plt.subplots(1, 2, figsize=(16, 9))
    fig.suptitle("数据规模同时改变延迟与召回", fontsize=27, fontweight="bold", x=0.07, ha="left", y=0.95)
    fig.text(0.07, 0.885, "同一批底稿向量与查询，三轮热态测量；误差线展示各轮最小值与最大值", fontsize=15, color=MUTED)

    for index_type, color, marker in (("FLAT", BLUE, "o"), ("HNSW", CORAL, "s")):
        stats = []
        for size in sizes:
            rows = matching(results["serial"], size=size, index_type=index_type)
            stats.append(range_stats([row["metrics"]["p50_ms"] for row in rows]))
        means = np.array([item[0] for item in stats])
        mins = np.array([item[1] for item in stats])
        maxs = np.array([item[2] for item in stats])
        ax_latency.errorbar(x, means, yerr=[means - mins, maxs - means], color=color, marker=marker, markersize=9, linewidth=2.8, capsize=6, label=index_type)
        for xi, value in zip(x, means):
            label_offset = 12 if index_type == "FLAT" else -24
            ax_latency.annotate(f"{value:.2f}ms", (xi, value), xytext=(0, label_offset), textcoords="offset points", ha="center", color=color, fontsize=12, fontweight="bold")
    ax_latency.set_title("热态 P50：三轮均值与范围", fontsize=19, pad=18)
    ax_latency.set_xticks(x, [f"{size:,}" for size in sizes])
    ax_latency.set_xlabel("向量数量")
    ax_latency.set_ylabel("P50 查询延迟（ms）")
    ax_latency.set_ylim(0, 44)
    ax_latency.legend(frameon=False, loc="upper left")
    style_axis(ax_latency)

    recalls = []
    for size in sizes:
        rows = matching(results["recall"], size=size)
        recalls.append(range_stats([row["recall_at_k_mean"] * 100 for row in rows]))
    means = np.array([item[0] for item in recalls])
    mins = np.array([item[1] for item in recalls])
    maxs = np.array([item[2] for item in recalls])
    ax_recall.bar(x, means, width=0.5, color=TEAL, alpha=0.9)
    ax_recall.errorbar(x, means, yerr=[means - mins, maxs - means], fmt="none", ecolor=INK, capsize=7, linewidth=1.8)
    for xi, value in zip(x, means):
        ax_recall.annotate(f"{value:.2f}%", (xi, value), xytext=(0, 12), textcoords="offset points", ha="center", color=TEAL, fontsize=14, fontweight="bold")
    ax_recall.set_title("HNSW Recall@50：三轮均值与范围", fontsize=19, pad=18)
    ax_recall.set_xticks(x, [f"{size:,}" for size in sizes])
    ax_recall.set_xlabel("向量数量")
    ax_recall.set_ylabel("Recall@50（%）")
    ax_recall.set_ylim(0, 115)
    style_axis(ax_recall)

    fig.text(0.07, 0.045, "128 维随机归一化向量，TopK=50，HNSW ef=64，每轮 100 次查询。FLAT 仅作为精确 ID 基线，不代表业务语义正确率。", fontsize=13, color=MUTED)
    fig.subplots_adjust(left=0.07, right=0.96, top=0.78, bottom=0.16, wspace=0.25)
    save_figure(fig, "02-scale-recall-latency.png")


def plot_startup_and_repeats(results):
    size = max(results["method"]["sizes"])
    fig, (ax_start, ax_repeat) = plt.subplots(1, 2, figsize=(16, 9))
    fig.suptitle("首次查询不一定最慢，P50 稳定也不代表尾部稳定", fontsize=26, fontweight="bold", x=0.07, ha="left", y=0.95)
    fig.text(0.07, 0.885, "启动观察与后续热态分开统计；所有轮次保留，不挑选最好的一次", fontsize=15, color=MUTED)

    x = np.arange(2)
    width = 0.32
    for offset, key, label, color in ((-width / 2, "first", "load 后第 1 次", VIOLET), (width / 2, "batch", "启动后前 20 次 P50", GOLD)):
        values = []
        for index_type in ("FLAT", "HNSW"):
            row = matching(results["startup"], size=size, index_type=index_type)[0]
            values.append(row["first_query_ms"] if key == "first" else row["first_20_queries"]["metrics"]["p50_ms"])
        bars = ax_start.bar(x + offset, values, width=width, color=color, label=label)
        for bar, value in zip(bars, values):
            ax_start.annotate(f"{value:.2f}", (bar.get_x() + bar.get_width() / 2, value), xytext=(0, 7), textcoords="offset points", ha="center", color=color, fontsize=12, fontweight="bold")
    ax_start.set_title("启动观察（20,000 条）", fontsize=19, pad=18)
    ax_start.set_xticks(x, ["FLAT", "HNSW"])
    ax_start.set_ylabel("延迟（ms）")
    ax_start.set_ylim(0, 43)
    ax_start.legend(frameon=False, loc="upper left")
    style_axis(ax_start)

    rounds = [1, 2, 3]
    for index_type, color, marker in (("FLAT", BLUE, "o"), ("HNSW", CORAL, "s")):
        rows = sorted(matching(results["serial"], size=size, index_type=index_type), key=lambda row: row["round"])
        p50 = [row["metrics"]["p50_ms"] for row in rows]
        p95 = [row["metrics"]["p95_ms"] for row in rows]
        ax_repeat.plot(rounds, p50, color=color, marker=marker, markersize=8, linewidth=2.6, label=f"{index_type} P50")
        ax_repeat.plot(rounds, p95, color=color, marker=marker, markersize=7, linewidth=2.2, linestyle="--", alpha=0.75, label=f"{index_type} P95")
        for xi, value in zip(rounds, p95):
            ax_repeat.annotate(f"{value:.1f}", (xi, value), xytext=(0, 9), textcoords="offset points", ha="center", color=color, fontsize=11)
    ax_repeat.set_title("热态三轮：P50 与 P95（20,000 条）", fontsize=19, pad=18)
    ax_repeat.set_xticks(rounds, ["第 1 轮", "第 2 轮", "第 3 轮"])
    ax_repeat.set_ylabel("延迟（ms）")
    ax_repeat.set_ylim(0, 65)
    ax_repeat.legend(frameon=False, ncol=2, loc="lower left")
    style_axis(ax_repeat)

    fig.text(0.07, 0.045, "“启动”指同进程创建、索引并 load 后的查询，不是操作系统冷缓存测试。每轮热态使用不同查询，并交替索引执行顺序。", fontsize=13, color=MUTED)
    fig.subplots_adjust(left=0.07, right=0.96, top=0.78, bottom=0.16, wspace=0.25)
    save_figure(fig, "03-startup-repeat-tail.png")


def plot_concurrency(results):
    levels = results["method"]["concurrency_levels"]
    x = np.arange(len(levels))
    fig, (ax_qps, ax_p95) = plt.subplots(1, 2, figsize=(16, 9))
    fig.suptitle("增加线程，没有带来线性吞吐增长", fontsize=27, fontweight="bold", x=0.07, ha="left", y=0.95)
    fig.text(0.07, 0.885, "20,000 条数据，只读线程池批处理，每档两轮；误差线与散点保留两轮结果", fontsize=15, color=MUTED)

    for index_type, color, marker in (("FLAT", BLUE, "o"), ("HNSW", CORAL, "s")):
        qps_stats = []
        p95_stats = []
        for level in levels:
            rows = matching(results["concurrent"], index_type=index_type, workers=level)
            qps_stats.append(range_stats([row["throughput_queries_per_second"] for row in rows]))
            p95_stats.append(range_stats([row["metrics"]["p95_ms"] for row in rows]))
        for axis, stats, unit in ((ax_qps, qps_stats, ""), (ax_p95, p95_stats, "ms")):
            means = np.array([item[0] for item in stats])
            mins = np.array([item[1] for item in stats])
            maxs = np.array([item[2] for item in stats])
            axis.errorbar(x, means, yerr=[means - mins, maxs - means], color=color, marker=marker, markersize=8, linewidth=2.6, capsize=6, label=index_type)
            for xi, level, value in zip(x, levels, means):
                rows = matching(results["concurrent"], index_type=index_type, workers=level)
                if axis is ax_qps:
                    row_values = [row["throughput_queries_per_second"] for row in rows]
                else:
                    row_values = [row["metrics"]["p95_ms"] for row in rows]
                axis.scatter([xi] * len(row_values), row_values, color=color, s=35, alpha=0.55, zorder=4)
                label_offset = 12 if axis is ax_qps or index_type == "FLAT" else -24
                axis.annotate(f"{value:.1f}{unit}", (xi, value), xytext=(0, label_offset), textcoords="offset points", ha="center", color=color, fontsize=11, fontweight="bold")

    ax_qps.set_title("批次吞吐：两轮平均与范围", fontsize=19, pad=18)
    ax_qps.set_ylabel("QPS（完成查询数 ÷ 墙钟时间）")
    ax_qps.set_ylim(0, 55)
    ax_p95.set_title("单请求 P95：两轮平均与范围", fontsize=19, pad=18)
    ax_p95.set_ylabel("P95 延迟（ms）")
    ax_p95.set_ylim(0, 205)
    for axis in (ax_qps, ax_p95):
        axis.set_xticks(x, [str(level) for level in levels])
        axis.set_xlabel("线程数")
        axis.legend(frameon=False, loc="upper left")
        style_axis(axis)

    fig.text(0.07, 0.045, "单请求延迟不含线程池排队；批次墙钟时间包含线程池与 Python 客户端开销。本图不是服务端最大容量测试，每批 100 次的 P99 不用于 SLO 验证。", fontsize=13, color=MUTED)
    fig.subplots_adjust(left=0.07, right=0.96, top=0.78, bottom=0.16, wspace=0.25)
    save_figure(fig, "04-concurrency-latency-throughput.png")


def font(size, bold=False, latin=False):
    path = FONT_LATIN_BOLD if latin and bold else FONT_LATIN if latin else FONT_BOLD if bold else FONT_REGULAR
    return ImageFont.truetype(path, size)


def hex_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def gradient(size, start, end, horizontal=False):
    w, h = size
    image = Image.new("RGBA", size)
    draw = ImageDraw.Draw(image)
    a, b = hex_rgb(start), hex_rgb(end)
    steps = w if horizontal else h
    for i in range(steps):
        t = i / max(1, steps - 1)
        color = tuple(round(a[j] * (1 - t) + b[j] * t) for j in range(3)) + (255,)
        draw.line((i, 0, i, h) if horizontal else (0, i, w, i), fill=color)
    return image


def add_ambient(image, color, center, radius, opacity=25):
    layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    x, y = center
    draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=hex_rgb(color) + (opacity,))
    layer = layer.filter(ImageFilter.GaussianBlur(radius // 3))
    image.alpha_composite(layer)


def rounded_card(image, box, fill=WHITE, radius=26, shadow=True):
    x1, y1, x2, y2 = box
    if shadow:
        layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer)
        draw.rounded_rectangle((x1 + 2, y1 + 8, x2 + 2, y2 + 10), radius=radius, fill=(30, 40, 45, 24))
        layer = layer.filter(ImageFilter.GaussianBlur(14))
        image.alpha_composite(layer)
    ImageDraw.Draw(image).rounded_rectangle(box, radius=radius, fill=fill)


def txt(draw, xy, value, size, color=INK, bold=False, anchor=None, latin=False, spacing=8, align="left"):
    use_latin = latin and value.isascii()
    draw.multiline_text(xy, value, font=font(size, bold, use_latin), fill=color, anchor=anchor, spacing=spacing, align=align)


def pill(draw, box, value, fill, color=WHITE, size=22):
    draw.rounded_rectangle(box, radius=(box[3] - box[1]) // 2, fill=fill)
    txt(draw, ((box[0] + box[2]) // 2, (box[1] + box[3]) // 2 - 1), value, size, color, True, "mm")


def make_cover():
    image = gradient((1600, 900), "#F8F5F0", "#EAF1F4", horizontal=True)
    add_ambient(image, VIOLET, (160, 130), 280, 22)
    add_ambient(image, TEAL, (1450, 730), 300, 23)
    draw = ImageDraw.Draw(image)
    pill(draw, (82, 72, 570, 130), "VECTOR DATABASE · BENCHMARK DESIGN", INK, WHITE, 19)
    txt(draw, (82, 215), "向量数据库实测", 66, INK, True)
    txt(draw, (82, 325), "怎样避免误导？", 68, VIOLET, True)
    txt(draw, (84, 460), "数据规模 · 预热 · 并发 · 指标设计", 32, MUTED)
    txt(draw, (84, 555), "不只问“多快”，还要问“多准、多稳、能否复现”", 27, INK, True)

    rounded_card(image, (1000, 170, 1510, 700), fill=(255, 255, 255, 242), radius=30)
    draw = ImageDraw.Draw(image)
    txt(draw, (1050, 214), "一个延迟数字之外", 31, INK, True)
    rows = [
        ("01", "Recall@K", "结果质量是否达标？", TEAL),
        ("02", "P50 · P95 · P99", "尾部波动去了哪里？", VIOLET),
        ("03", "QPS × 并发", "吞吐能否随负载扩展？", CORAL),
        ("04", "轮次 + 原始数据", "别人能否重新验证？", GOLD),
    ]
    for i, (num, title, note, color) in enumerate(rows):
        y = 294 + i * 88
        draw.ellipse((1050, y, 1100, y + 50), fill=color)
        txt(draw, (1075, y + 25), num, 19, WHITE, True, "mm", latin=True)
        txt(draw, (1124, y - 2), title, 26, color, True)
        txt(draw, (1124, y + 38), note, 21, MUTED)
    draw.line((82, 790, 1510, 790), fill=GRID, width=2)
    txt(draw, (82, 825), "Milvus Lite 对照实验 · 完整脚本 · 原始 JSON · 多轮图表", 24, MUTED)
    txt(draw, (1510, 825), "2026.11", 24, MUTED, False, "ra", latin=True)
    image.convert("RGB").save(BASE_DIR / "01-cover.png", "PNG", optimize=True)
    print("已生成: 01-cover.png")


def make_protocol():
    image = gradient((1600, 900), "#F8F6F2", "#EDF2F4", horizontal=True)
    add_ambient(image, BLUE, (1450, 130), 260, 20)
    draw = ImageDraw.Draw(image)
    txt(draw, (70, 55), "可信向量数据库实测的六个步骤", 50, INK, True)
    txt(draw, (72, 137), "先定义质量与服务等级，再比较速度；从实验设计开始就保留复核证据", 27, MUTED)

    steps = [
        ("01", "定义验收门槛", "Recall、P95、错误率\n目标并发与资源预算", VIOLET),
        ("02", "固定数据与版本", "规模、维度、过滤、TopK\n模型、客户端与服务端", BLUE),
        ("03", "拆分成本阶段", "写入、索引、flush、load\n不用混合总耗时替代", GOLD),
        ("04", "区分启动与热态", "独立预热查询\n说明缓存与进程状态", CORAL),
        ("05", "目标负载下测量", "质量、延迟、吞吐、资源\n同时记录，不单独排名", TEAL),
        ("06", "重复并公开原始数据", "交替顺序、保留全部轮次\n附脚本、JSON 与局限", VIOLET),
    ]
    positions = [(60, 230), (555, 230), (1050, 230), (60, 500), (555, 500), (1050, 500)]
    for (num, title, note, color), (x, y) in zip(steps, positions):
        rounded_card(image, (x, y, x + 440, y + 220), radius=24)
        draw = ImageDraw.Draw(image)
        draw.ellipse((x + 26, y + 26, x + 82, y + 82), fill=color)
        txt(draw, (x + 54, y + 54), num, 22, WHITE, True, "mm", latin=True)
        txt(draw, (x + 104, y + 32), title, 28, color, True)
        txt(draw, (x + 30, y + 112), note, 23, INK, spacing=14)

    rounded_card(image, (180, 774, 1420, 836), fill=INK, radius=20, shadow=False)
    draw = ImageDraw.Draw(image)
    txt(draw, (800, 805), "达到召回门槛之后再比速度 · 不用本地 Lite 结果代替生产容量结论", 26, WHITE, True, "mm")
    txt(draw, (70, 866), "实验设计框架：用于减少误导，不代表 Milvus 官方固定测试流程。", 20, MUTED)
    image.convert("RGB").save(BASE_DIR / "05-benchmark-protocol.png", "PNG", optimize=True)
    print("已生成: 05-benchmark-protocol.png")


def main():
    results = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    assert len(results["startup"]) == 4
    assert len(results["serial"]) == 12
    assert len(results["recall"]) == 6
    assert len(results["concurrent"]) == 12
    make_cover()
    plot_scale(results)
    plot_startup_and_repeats(results)
    plot_concurrency(results)
    make_protocol()
    print("PASS: 3 张图直接读取原始 JSON，2 张图为原创信息图")


if __name__ == "__main__":
    main()
