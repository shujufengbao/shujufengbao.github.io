# Tech Blog Workflow

一个跨智能体的 AI 科技博文工作流技能：用一条自然语言指令找候选，用第二条指令在确认后生成经过核验的 Markdown 博文、配图和实测材料。

核心入口是 `SKILL.md`，遵循 Agent Skills 通用目录结构。Kimi Code、Claude Code、Codex 和其他兼容工具共享同一份流程，不为每个平台维护不同提示词。当前版本见 `skill.json` 和 `CHANGELOG.md`。

## 能力地图

| 阶段 | 实际能力 | 主要证据 |
|---|---|---|
| 发现 | 热榜读取、旧稿去重、编号讨论、确认闸门 | 编号候选与来源日期 |
| 核验 | 原始来源、事实矩阵、三种日期、归属和边界 | `source-matrix` 与参考资料 |
| 实测 | 对照、预热、并发、样本、原始数据和失败轮次 | 脚本、JSON、实验报告 |
| 表达 | 正文模板、原创封面、数据图、逐张视觉检查 | Markdown 与最终 PNG |
| 校验 | H1、代码围栏、本地链接、图片完整性和尺寸 | `validate_article.py` 输出 |
| 安装 | Kimi、Claude、Codex、通用目标、覆盖保护和备份 | `install_skill.py` 输出 |
| 自检 | 技能结构、Python、Pillow、目录和人工能力清单 | `doctor.py` 报告 |
| 分享 | 秘密文件阻止、逐文件哈希、manifest、ZIP 验证 | `package_skill.py` 与 `.sha256` |

“完整”指覆盖选题到交付的闭环，不表示脱离智能体独立运行，也不表示未经比较的行业绝对第一。

## 两条命令

### 1. 一键找文章／找选题

```text
使用 tech-blog-workflow 找选题，热榜地址是 https://tophub.today/c/tech，文章目录是 文章。只给候选，不要创作。
```

智能体读取热榜和现有内容库，输出 6～10 个编号候选，包含来源、日期、建议角度、与旧稿的关系和核验风险。**此阶段不写正文。**

### 2. 一键生成博文

```text
使用 tech-blog-workflow 写第 1 个，保存到 文章，按项目现有风格完成正文、配图、验证和选题库更新。
```

确认后才执行原始资料复核、写作、必要的真实实验、原创配图、最终校验、选题库和 handoff 更新。

如果只输入“写第 1 个”或“常规候选 2，继续”，技能会映射到最近一次候选列表；指向不明确时重新展示候选，不猜测。

## 安装

在本目录执行。所有安装命令默认复制完整技能目录，目标已存在时拒绝覆盖。

### 项目级：预览三个客户端的目标路径

```bash
python scripts/install_skill.py --agent all --scope project --repo-root /path/to/project --dry-run
```

确认后安装：

```bash
python scripts/install_skill.py --agent all --scope project --repo-root /path/to/project
```

对应目录：

| 客户端 | 项目级目录 | 用户级目录 |
|---|---|---|
| Kimi Code | `.kimi-code/skills/tech-blog-workflow/` | `~/.kimi-code/skills/tech-blog-workflow/` |
| Claude Code | `.claude/skills/tech-blog-workflow/` | `~/.claude/skills/tech-blog-workflow/` |
| Codex | `.agents/skills/tech-blog-workflow/` | `~/.agents/skills/tech-blog-workflow/` |

用户级安装示例：

```bash
python scripts/install_skill.py --agent kimi --scope user --dry-run
python scripts/install_skill.py --agent kimi --scope user
```

其他 Agent Skills 工具：

```bash
python scripts/install_skill.py --target /path/to/skills/tech-blog-workflow --dry-run
python scripts/install_skill.py --target /path/to/skills/tech-blog-workflow
```

确认需要更新已有目录时使用 `--force`，脚本会先创建带时间戳的备份，再复制新版本。

## 客户端调用

| 客户端 | 显式调用示例 |
|---|---|
| Kimi Code | `/skill:tech-blog-workflow 找选题` |
| Claude Code | `/tech-blog-workflow 找选题` |
| Codex | `$tech-blog-workflow 找选题` |
| 其他兼容工具 | 使用该工具的技能调用方式，或直接说“使用 tech-blog-workflow 找选题” |

不同客户端版本的参数写法可能变化，核心的“找选题 → 编号确认 → 写博文”自然语言协议不变。

## 环境自检

```bash
python scripts/doctor.py --repo-root /path/to/project
```

检查 Python、Pillow、技能文件、frontmatter、引用资产、文章目录和选题库。`--json` 可输出机器可读报告。浏览、代码场景和视觉检查仍需智能体确认，不能用本地 doctor 代替。

## 单独校验文章

```bash
python scripts/validate_article.py /path/to/article.md
```

要求封面和内容图统一为 1600×900 时：

```bash
python scripts/validate_article.py /path/to/article.md --width 1600 --height 900
```

脚本检查：

- UTF-8、唯一 H1、代码围栏和常见占位符；
- Markdown 图片及本地链接是否存在；
- 已安装 Pillow 时，检查图片完整性和尺寸；
- 列出外部 URL，提醒智能体用浏览器核对实际内容。

静态脚本不能代替事实核验、真实实验、图像视觉检查和用户场景验收。

## 生成和验证分享包

```bash
python scripts/package_skill.py --dry-run
python scripts/package_skill.py
python scripts/package_skill.py --verify ../分享包/tech-blog-workflow-share.zip
```

默认在技能目录旁生成 `tech-blog-workflow-share.zip` 和 `.zip.sha256`。ZIP 内含每个文件的 SHA-256 与 `manifest.json`，接收方可以验证文件集合、大小和哈希。缓存、数据库、依赖目录、符号链接和常见秘密文件会阻止或排除打包；目标已存在时必须显式 `--force` 才替换。

本地 ZIP 不等于已上传。公开分享前由作者选择许可证、实际上传文件，再把下载地址和 ZIP 校验和一起发布。

## 目录

```text
tech-blog-workflow/
├── SKILL.md
├── README.md
├── CHANGELOG.md
├── skill.json
├── agents/
│   └── openai.yaml
├── assets/
│   ├── article-template.md
│   ├── completion-record-template.md
│   ├── discovery-template.md
│   ├── experiment-report-template.md
│   ├── project-config.example.json
│   ├── source-matrix-template.md
│   └── validation-report-template.md
├── references/
│   ├── agent-adaptation.md
│   ├── creation.md
│   ├── discovery.md
│   ├── experiment-design.md
│   ├── publishing.md
│   └── source-verification.md
└── scripts/
    ├── doctor.py
    ├── install_skill.py
    ├── package_skill.py
    └── validate_article.py
```

## 环境与边界

- Python 3.8 及以上；核心脚本只使用标准库。
- Pillow 是可选依赖，用于图片校验，不会因为运行技能而自动安装。
- 热榜浏览、事实判断、代码运行和图片视觉检查由当前智能体的工具完成。
- `project-config.example.json` 是默认配置示例；项目已有规则和用户需求始终优先。
- 本技能默认不发布、不提交、不推送，也不自动安装到用户目录。
- 没有浏览、执行或视觉能力时必须明确未完成项，不能编造已核验、已实测或已检查。
