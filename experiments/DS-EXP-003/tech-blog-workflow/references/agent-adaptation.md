# 跨智能体适配

## 1. 能力映射

核心流程不依赖某个产品的专用工具名，按下表映射：

| 需要的能力 | 通用做法 | 缺失时的处理 |
|---|---|---|
| 浏览网页 | 使用内置浏览器、搜索、URL 抓取或用户提供网页 | 明确无法核实当前热点，不编造榜单 |
| 读取项目 | 使用文件读取、搜索和目录工具 | 用安全的 shell 只读命令替代 |
| 修改文件 | 使用原生编辑工具，先读后改 | 用脚本写入新文件；不覆盖未读原稿 |
| 运行代码 | 使用项目现有工具链和环境 | 说明受阻原因，不伪造运行结果 |
| 查看图片 | 使用图像读取或多模态工具 | 标记未视觉检查，不声称逐张检查 |
| 外部发布 | 仅在用户明确要求后使用对应平台能力 | 默认只保存本地文件 |

## 2. 安装目录

项目级安装：

| 智能体 | 目标目录 | 常见显式调用 |
|---|---|---|
| Kimi Code | `.kimi-code/skills/tech-blog-workflow/` | `/skill:tech-blog-workflow` |
| Claude Code | `.claude/skills/tech-blog-workflow/` | `/tech-blog-workflow` |
| Codex | `.agents/skills/tech-blog-workflow/` | `$tech-blog-workflow` |
| 其他 Agent Skills 工具 | 该工具指定的技能目录 | 使用其技能名或自然语言 |

用户级安装分别位于：

- `~/.kimi-code/skills/tech-blog-workflow/`
- `~/.claude/skills/tech-blog-workflow/`
- `~/.agents/skills/tech-blog-workflow/`

用随附安装脚本，不要手工复制一半目录：

```bash
python scripts/install_skill.py --agent all --scope project --repo-root . --dry-run
python scripts/install_skill.py --agent all --scope project --repo-root .
```

其他工具：

```bash
python scripts/install_skill.py --target /path/to/skills/tech-blog-workflow --dry-run
```

目标已存在时默认拒绝覆盖。只有确认需要更新时才使用 `--force`，脚本会先创建备份。

## 3. 一键用法

找选题：

```text
使用 tech-blog-workflow 找选题，热榜地址是 https://tophub.today/c/tech，文章目录是 文章。只给候选，不要创作。
```

确认后创作：

```text
使用 tech-blog-workflow 写第 1 个，保存到 文章，按项目现有风格完成正文、配图、验证和选题库更新。
```

单独校验：

```text
使用 tech-blog-workflow 校验 文章/某篇文章.md。
```

显式命令的参数写法可能随客户端版本变化，但自然语言入口保持一致。

## 4. 官方格式参考

- Agent Skills 开放标准：https://agentskills.io/
- Claude Code Skills：https://code.claude.com/docs/en/skills
- OpenAI Codex Skills：https://developers.openai.com/codex/skills
- Kimi Code Skills：https://www.kimi.com/code/docs/en/kimi-code-cli/customization/skills.html

`agents/openai.yaml` 是可选界面元数据，不替代 `SKILL.md`。其他客户端可能忽略它，不影响核心流程。
