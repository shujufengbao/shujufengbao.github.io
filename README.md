# DataStorm｜数据风暴

DataStorm 的品牌主入口、全网账号汇总、内容与实验归档网站。

正式访问地址：**https://shujufengbao.github.io/**

当前只使用组织 GitHub Pages，不启用自定义域名。页面正文、页眉页脚和社交分享图不展示站点域名。

## 本地开发

要求 Node.js 22 或兼容的更新版本。

```bash
npm ci
npm run dev
```

检查与正式构建：

```bash
npm run check
npm run build
npm run preview
```

构建输出为 `dist/`。

## 页面与栏目

| 路径 | 内容 |
|---|---|
| `/` | 品牌首页、账号、精选内容、实验和项目方向 |
| `/ai-first-aid/` | 🤖 AI急救室：AI不会取代你，但会用AI的人会 |
| `/teardown/` | 🔧 拆轮子：拆了轮子，才不会迷路 |
| `/tools/` | 🛠️ 工具箱：你的时间很贵，工具要选对的 |
| `/anti-anxiety/` | 💡 反焦虑：大环境改变不了，但你可以 |
| `/experiments/` | 实验与产品验证 |
| `/accounts/` | 全网账号与公众号二维码 |
| `/about/` | 个人与品牌介绍 |
| `/rss.xml` | 内容 RSS |
| `/sitemap-index.xml` | Sitemap |

旧内容栏目地址通过 `astro.config.mjs` 跳转到新地址。全站使用根路径 `/`，不包含仓库名前缀。

## 内容维护

- 品牌与组织仓库：`src/data/site.ts`
- 平台账号：`src/data/accounts.ts`
- 栏目：`src/data/categories.ts`
- 文章：`src/data/content.ts`
- 实验：`src/data/experiments.ts`

账号只有存在真实 `url` 时才渲染为链接。小红书、抖音显示“敬请期待”，不使用空链接或虚假地址。

公众号真实二维码：`public/brand/wechat-qr.png`。

## 深浅色主题

右上角提供“自动 → 浅色 → 深色”三态切换。默认跟随操作系统，手动选择保存在浏览器本地；自动模式会响应系统主题变化。首屏脚本在绘制前恢复设置，避免明暗闪烁。

## 加载优化

- 不请求外部字体或第三方前端脚本；
- 使用 Astro 静态输出，无客户端框架运行时；
- 头像使用渐进式 JPEG，从约 485 KiB 降至约 113 KiB；
- 文章列表使用独立的 800×450 缩略图并延迟加载，8 张列表图片总体积较原图减少约 72%；
- 文章详情仍保留原始 PNG，避免压缩正文图表；
- 图片声明宽高，减少布局偏移。

## GitHub Pages 部署

```text
组织：shujufengbao
仓库：shujufengbao.github.io
默认分支：main
Pages：https://shujufengbao.github.io/
```

`.github/workflows/deploy.yml` 在推送到 `main` 或手动触发时执行 `npm ci`、构建 `dist` 并发布到 GitHub Pages。

## 当前状态

- 仓库位于 `shujufengbao` 组织；
- Pages 使用 GitHub Actions 和强制 HTTPS；
- 未启用自定义域名；
- 本次临时添加的 DNS 自定义记录已删除，Nameservers 未更改；
- 小红书、抖音未创建，保留“敬请期待”。
