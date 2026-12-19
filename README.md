# DataStorm｜数据风暴

`datastrom.net` 是 **DataStorm 的品牌主入口、全网账号汇总、内容与实验归档网站**，不是单纯的个人技术博客。

正式地址：**https://datastrom.net**

- 品牌展示：`DataStorm`；正式域名保持为 `datastrom.net`
- 代码、canonical、RSS、Sitemap、Open Graph：统一使用小写 `datastrom.net`
- 自定义域名下 `base` 为 `/`，资源和内部链接不包含 `/shujufengbao/`

## 本地开发

要求 Node.js 22 或兼容的更新版本。

```bash
npm ci
npm run dev
```

类型检查、正式构建和本地预览：

```bash
npm run check
npm run build
npm run preview
```

构建输出为 `dist/`。部署工作流位于 `.github/workflows/deploy.yml`，推送到 `main` 或手动触发后，使用 GitHub Actions 构建并发布到 GitHub Pages。

## 深浅色主题

右上角提供“自动 → 浅色 → 深色”三态切换。默认自动跟随操作系统，手动选择保存在浏览器 `localStorage`；系统主题变化时，自动模式会同步更新。首屏内联脚本会在页面绘制前恢复设置，避免明暗闪烁。

## 页面

| 路径 | 内容 |
|---|---|
| `/` | 品牌主入口、账号矩阵、精选内容、精选实验、产品方向和关于摘要 |
| `/accounts/` | 全网账号汇总与真实状态 |
| `/about/` | 个人简介、技术资产、品牌迁移说明和联系方式 |
| `/experiments/` | 可复现实验与副业产品验证 |
| `/ai-first-aid/` | 🤖 AI急救室：AI不会取代你，但会用AI的人会 |
| `/teardown/` | 🔧 拆轮子：拆了轮子，才不会迷路 |
| `/tools/` | 🛠️ 工具箱：你的时间很贵，工具要选对的 |
| `/anti-anxiety/` | 💡 反焦虑：大环境改变不了，但你可以 |
| `/rss.xml` | 全站内容摘要 RSS |
| `/sitemap-index.xml` | Astro Sitemap |

旧 `/insights/`、`/ai/`、`/lab/` 栏目及对应文章地址通过 `astro.config.mjs` 永久跳转到新栏目，不直接删除历史访问路径。

## 内容配置

- 品牌与仓库：`src/data/site.ts`
- 平台账号：`src/data/accounts.ts`
- 内容分类：`src/data/categories.ts`
- 文章与内容摘要：`src/data/content.ts`
- 实验与产品验证：`src/data/experiments.ts`
- 公共图片：`public/images/`
- 品牌头像：`public/brand/avatar.png`
- 社交分享图：`public/images/og-image.png`

### 账号规则

账号统一在 `src/data/accounts.ts` 维护，每个账号包含：

```text
platform / displayName / url / description / status / icon / order / featured
```

`status` 支持：

- `active`：已上线；
- `migrating`：迁移中；
- `planned`：敬请期待。

只有 `url` 存在时，账号卡片才渲染为链接。没有真实 URL 的已上线账号显示“主页地址待补充”，`planned` 账号显示“敬请期待”，不会生成 `#`、空地址或猜测的平台地址。

公众号没有主页 URL 时支持二维码。将**真实二维码**放到：

```text
public/brand/wechat-qr.png
```

账号配置使用 `/brand/wechat-qr.png`，真实二维码已放入该路径。组件会在构建时检查文件是否存在；未来替换图片后重新构建即可更新，缺失时会显示“二维码待补充”，不会显示破损图片或伪造二维码。

当前账号来源：

- GitHub：`https://github.com/shujufengbao`，由现有仓库远程地址核实；
- CSDN“数据风暴 DataStorm”：`https://hiszm.blog.csdn.net/`，由作者提供；
- 公众号“何止代码”：已配置作者提供的真实二维码；
- 小红书、抖音：敬请期待，无链接；

## 实验资产

网站仓库同时保留复现材料：

```text
experiments/
├── DS-EXP-001/  # Milvus 基准方法、脚本、原始 JSON 与图表
├── DS-EXP-002/  # Schema RAG 演示、依赖与运行说明
└── DS-EXP-003/  # tech-blog-workflow 产品验证原型
```

各目录的 README 或工作流说明记录运行方式和证据边界。随机向量、本地 Milvus Lite、模拟表和教学 SQL 均不代表生产性能或通用准确率。

## GitHub Pages 部署

目标设置：

```text
GitHub 用户名：hiszm
仓库名：shujufengbao
默认分支：main
```

仓库名不影响最终自定义域名。

### 1. 推送网站代码

将本目录作为 `shujufengbao` 仓库的根目录，确保包含：

```text
src/
public/
experiments/
.github/workflows/deploy.yml
package.json
package-lock.json
astro.config.mjs
```

提交和推送需要在目标仓库中单独执行，本项目构建不会自动提交或推送。

### 2. 启用 Pages

进入 GitHub 仓库：

```text
Settings
→ Pages
→ Build and deployment
→ Source
→ GitHub Actions
```

然后进入 **Actions**，确认 `Deploy to GitHub Pages` 已成功运行。

### 3. 先填写自定义域名

仍然在 **Settings → Pages**，在 **Custom domain** 中填写：

```text
datastrom.net
```

点击 **Save**。DNS 尚未配置时出现检查失败是正常的。

先在 GitHub 添加自定义域名，再修改 DNS，可以降低域名被其他 Pages 项目占用的风险。使用自定义 Actions 工作流时，GitHub 不一定会自动创建 `CNAME`，现有流程不依赖手动添加该文件。

## Spaceship DNS 配置

Spaceship 只负责域名与 DNS，GitHub 仓库保存代码，Actions 负责构建，Pages 负责托管。

### 第一步：确认 Nameservers

登录 Spaceship，进入：

```text
Advanced DNS Manager
→ datastrom.net
→ Nameservers
```

- **Spaceship DNS**：继续在 Spaceship 添加下面的记录。
- **Custom DNS**：DNS 实际由其他服务商管理，例如 Cloudflare。应去当前 Nameserver 对应的平台配置，不要仅因教程而随意切换 Nameservers。

### 第二步：进入 Custom records

使用 Spaceship DNS 时：

```text
Advanced DNS Manager
→ datastrom.net
→ DNS records
→ Custom records
→ Add record
```

### 第三步：添加根域名 A 记录

逐条添加：

| Type | Host Name | Value | TTL |
|---|---|---|---|
| A | `@` | `185.199.108.153` | Automatic 或 1 hour |
| A | `@` | `185.199.109.153` | Automatic 或 1 hour |
| A | `@` | `185.199.110.153` | Automatic 或 1 hour |
| A | `@` | `185.199.111.153` | Automatic 或 1 hour |

`@` 表示 `datastrom.net`，不要填写成 `datastrom.net.datastrom.net`，也不要给根域名添加 CNAME。

### 第四步：添加 www CNAME

| Type | Host Name | Value | TTL |
|---|---|---|---|
| CNAME | `www` | `shujufengbao.github.io` | Automatic 或 1 hour |

即使使用项目仓库，CNAME 也只指向 GitHub 用户名，不包含仓库名。

正确：

```text
shujufengbao.github.io
```

错误：

```text
https://shujufengbao.github.io
shujufengbao.github.io/
shujufengbao.github.io/shujufengbao
```

### 第五步：清理冲突记录

检查 `@`：

- 删除原停车页 A 记录以及其他冲突的 A、AAAA、ALIAS、ANAME；
- 删除指向旧网站的 URL Redirect；
- 不添加 `@` 的 CNAME。

检查 `www`：

- 删除旧的 A、AAAA 或 CNAME；
- 只保留刚添加的 GitHub CNAME。

其他注意事项：

- 不添加 `*.datastrom.net` 通配符记录；
- 不删除正在使用的 MX、SPF、DKIM 等邮箱记录；
- 初期不必添加 AAAA；
- 不需要为了 GitHub Pages 关闭 DNSSEC；
- 如果存在 CAA 记录，确保允许 `letsencrypt.org`，否则可能影响 HTTPS 证书。

## 开启 HTTPS

普通 DNS 记录通常需要几分钟到数小时传播，Nameserver 变更可能更慢。可使用 Spaceship Advanced DNS 中的 Propagation Checker 辅助检查。

DNS 生效后回到 **GitHub 仓库 → Settings → Pages**：

1. 确认 Custom domain 仍为 `datastrom.net`；
2. 确认 DNS Check 通过；
3. 等待 HTTPS 证书生成；
4. 勾选 **Enforce HTTPS**。

正确配置后，证书仍可能需要最多约一小时。若 DNS 刚修改且持续失败，可在 Pages 设置中移除并重新添加自定义域名，以重新触发证书流程。

预期访问逻辑：

```text
http://datastrom.net
→ https://datastrom.net

https://www.datastrom.net
→ https://datastrom.net
```

GitHub 会在根域名和正确配置的 `www` 之间处理重定向。

## 验证

macOS 或 Linux：

```bash
dig datastrom.net A +short
dig www.datastrom.net CNAME +short

curl -I https://datastrom.net
curl -I https://www.datastrom.net
```

Windows PowerShell：

```powershell
Resolve-DnsName datastrom.net -Type A
Resolve-DnsName www.datastrom.net -Type CNAME
```

预期：

- 根域名返回四组 GitHub Pages IP；
- `www.datastrom.net` 返回 `shujufengbao.github.io.`；
- `www` 自动跳转到根域名；
- 根域名返回正常页面，而不是 GitHub 404。

## 常见问题

| 问题 | 优先检查 |
|---|---|
| DNS check unsuccessful | Nameserver 是否真在 Spaceship、记录是否填错、是否有旧记录 |
| 域名显示 GitHub 404 | Actions 是否成功、Pages 是否启用、Custom domain 是否一致 |
| 首页可开但 CSS／图片 404 | `site`、`base` 和资源路径是否误含 `/shujufengbao/` |
| `www` 无法访问 | CNAME 是否误写仓库名、斜杠或 `https://` |
| HTTPS 一直不可用 | 多余 A／AAAA／CNAME、CAA 是否允许 Let’s Encrypt、是否需重新触发证书 |
| 循环跳转 | 是否同时配置 Spaceship URL Redirect、Cloudflare 代理或其他跳转 |
| 时好时坏 | DNS 是否仍在传播，或多个 DNS 服务商之间是否存在冲突 |

## 部署记录

2026-12-19 已执行：

- 网站推送至 `shujufengbao/shujufengbao` 的 `main` 分支，部署提交为 `c1df058`；
- GitHub Actions 运行 `50450679891` 的 build 与 deploy 均成功；
- GitHub Pages 使用 `workflow`，Custom domain 为 `datastrom.net`；
- Spaceship Nameservers 保持 `launch1.spaceship.net`、`launch2.spaceship.net`；
- 根域名四条 GitHub A 记录和 `www CNAME shujufengbao.github.io` 已保存，并在权威 Nameserver 验证；
- 通过 GitHub 节点验证首页、账号页、栏目、文章、RSS 和公众号二维码均返回 200；
- HTTPS 证书已签发，Enforce HTTPS 已开启；`https://datastrom.net` 返回 200，`https://www.datastrom.net` 跳转到根域名。

小红书、抖音仍为敬请期待，未创建账号或虚假链接。
