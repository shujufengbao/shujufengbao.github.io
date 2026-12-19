import type { CategorySlug } from './categories';

export interface ArticleSection {
  heading: string;
  paragraphs: string[];
  bullets?: string[];
}

export interface Article {
  slug: string;
  category: CategorySlug;
  title: string;
  excerpt: string;
  archivedAt: string;
  readingTime: number;
  tags: string[];
  cover: string;
  featured: boolean;
  sections: ArticleSection[];
  relatedExperiment?: string;
}

export const articles: Article[] = [
  {
    slug: 'ai-memory-handoff',
    category: 'ai-first-aid',
    title: 'AI 编程总是“失忆”？用 HANDOFF.md 让下一次会话接着干',
    excerpt: '新会话反复解释、重复修改，不一定是模型变差，而是项目状态没有交接。把进度、证据和下一步写清楚。',
    archivedAt: '2026-12-19',
    readingTime: 8,
    tags: ['AI 急救', 'HANDOFF', '上下文管理'],
    cover: '/images/content/ai-handoff.png',
    featured: true,
    sections: [
      {
        heading: '真正让人返工的是状态丢失',
        paragraphs: ['上一次会话已经修改代码、跑过测试，新会话却重新分析甚至覆盖已有成果，通常不是 AI 突然变笨，而是当前进度只存在于上一轮对话里。对话结束后，文件还在，决策和验证记录却丢了。', 'HANDOFF.md 的作用就是交接当前任务：目标是什么、已经完成什么、哪些结论经过验证、下一步从哪里继续。它不是聊天记录，也不需要复制整段对话。'],
      },
      {
        heading: '先写清楚三类信息',
        paragraphs: ['一份能用的交接文档不需要很长，但必须能让下一个接手者核对真实状态。AI 读取文档后，仍应检查实际文件、Git 状态和测试结果，而不是把交接内容当成永远最新的事实。'],
        bullets: ['目标与验收：交付物、保存位置和完成标准。', '状态与证据：已改文件、已执行命令、通过和未覆盖的验证。', '待办与边界：下一步、已知风险、不能覆盖的用户修改。'],
      },
      {
        heading: 'HANDOFF.md 不保证被自动读取',
        paragraphs: ['它不是所有 AI 工具共同遵守的标准入口。可以在项目长期指令中明确要求新任务先读交接文档，再由交接文档记录动态进度。', 'CLAUDE.md 或 AGENTS.md 更适合保存稳定的项目规则，HANDOFF.md 保存当前任务状态。三者分工，而不是重复写同一份说明。'],
      },
    ],
  },
  {
    slug: 'warehouse-retrieval-selection',
    category: 'teardown',
    title: 'B 端答疑助手不能只靠向量库：数仓存储与检索选型实践',
    excerpt: '员工问的是业务答案，不是相似文本。拆开事实、指标、权限与检索副本，才能选对存储组合。',
    archivedAt: '2026-12-19',
    readingTime: 8,
    tags: ['B 端答疑', '数仓', '检索架构'],
    cover: '/images/content/warehouse-retrieval.png',
    featured: false,
    sections: [
      {
        heading: '先区分问题，再选择技术',
        paragraphs: [
          'B 端答疑助手可能同时面对制度解释、订单进度、经营指标、接口排障和坐席话术。它们看起来都能归入“问答”，背后的数据形态却完全不同。把所有材料切片后写入向量库，只会让系统在最需要精确事实时失去依据。',
          '制度与手册适合检索原文，实时订单需要业务接口或受控数据库，指标问题必须经过统一口径与语义层。向量索引可以保存检索副本，但不应替代权限系统和事实来源。',
        ],
      },
      {
        heading: '存储选型围绕责任边界展开',
        paragraphs: ['关系型数据库负责事务与精确状态，数仓负责历史分析，搜索引擎负责关键词与过滤，向量数据库负责语义召回。一个项目可以同时需要它们，关键是明确每种存储对什么结果负责。'],
        bullets: ['事实是否最新，由源系统与同步链路保证。', '指标是否一致，由指标定义、粒度和过滤条件保证。', '回答是否可信，由引用、权限和结果验证共同保证。'],
      },
      {
        heading: '评估答案，而不是只评估召回',
        paragraphs: ['检索命中并不等于业务回答正确。评估集应覆盖无答案、跨权限、口径冲突和需要实时数据的场景，并分别记录检索、生成、执行与最终答案的问题。'],
      },
    ],
  },
  {
    slug: 'customer-service-vector-storage',
    category: 'teardown',
    title: '智能客服数据存储与向量数据库选型：从公开方案看架构取舍',
    excerpt: '结合快手、得物等公开实践，梳理客服知识库中的业务事实、检索副本和分析数仓。',
    archivedAt: '2026-12-19',
    readingTime: 7,
    tags: ['智能客服', '向量数据库', '公开案例'],
    cover: '/images/content/customer-service-storage.png',
    featured: false,
    sections: [
      {
        heading: '公开案例提供线索，不是现成答案',
        paragraphs: ['公开技术文章能帮助理解某团队在特定阶段的方案，但不能据此推断其当前完整内部架构。选型时还要回到自己的数据规模、更新频率、过滤方式、延迟目标与运维能力。'],
      },
      {
        heading: '客服数据不只有一种',
        paragraphs: ['知识文档、商品信息、工单、会话与指标数据的更新方式和一致性要求不同。合理架构通常让业务数据库继续承担事实源职责，把可重建的向量索引用于检索，并把分析任务留在数仓。'],
        bullets: ['先确定数据owner与更新机制。', '把租户、权限和元数据过滤放进检索设计。', '为错误回答保留追溯原文和版本的入口。'],
      },
      {
        heading: '不要用单一 QPS 做最终决定',
        paragraphs: ['除了吞吐，还要核对召回质量、过滤正确率、索引更新、备份恢复与故障降级。真正需要优化的是满足业务质量门槛后的总成本。'],
      },
    ],
  },
  {
    slug: 'prompt-skill-mcp-agent',
    category: 'teardown',
    title: '提示词、Skill、MCP、Agent 总分不清？用一张工作分工图讲明白',
    excerpt: '把四个概念放回一次真实任务：谁定义目标，谁沉淀流程，谁连接工具，谁负责执行。',
    archivedAt: '2026-12-19',
    readingTime: 6,
    tags: ['Agent', 'Skill', 'MCP'],
    cover: '/images/content/ai-concepts.png',
    featured: false,
    sections: [
      {
        heading: '四个概念不在同一层级',
        paragraphs: ['提示词表达任务要求，Skill 封装可复用的方法与资源，MCP 提供连接外部工具和数据的协议，Agent 则根据目标选择步骤并调用能力。把它们当成同义热词，会导致职责混乱。'],
      },
      {
        heading: '用一次工单处理理解分工',
        paragraphs: ['当 Agent 处理订单超时问题时，提示词说明交付标准，Skill 提供排查步骤，MCP 让模型以统一方式调用订单系统或日志工具。真正执行前仍需权限控制，写操作还需要额外的安全边界。'],
        bullets: ['提示词：这次要完成什么。', 'Skill：这类任务怎样做才稳定。', 'MCP：外部能力如何被发现和调用。', 'Agent：如何规划、选择并验证执行结果。'],
      },
      {
        heading: '复用不等于自动化一切',
        paragraphs: ['把流程写成 Skill 可以减少重复沟通，但不能保证工具永远可用，也不能替代事实核验。每次扩展自动化范围，都应同时定义失败处理和人工接管点。'],
      },
    ],
  },
  {
    slug: 'kimi-open-weight-checklist',
    category: 'tools',
    title: '模型开放权重之后：下载、许可证与本地部署门槛怎么核对',
    excerpt: '“开放”不等于无条件使用。用一份核对清单分清权重、协议、硬件需求与真实部署成本。',
    archivedAt: '2026-12-19',
    readingTime: 7,
    tags: ['开放权重', '许可证', '本地部署'],
    cover: '/images/content/open-weight.png',
    featured: true,
    sections: [
      {
        heading: '先确认发布对象',
        paragraphs: ['模型发布信息里需要分清权重文件、推理代码、许可证和量化版本。网页可试用的模型，不代表对应权重已经开放；能下载，也不代表任意商业使用都被允许。'],
      },
      {
        heading: '部署门槛不能只看参数规模',
        paragraphs: ['磁盘空间、显存、内存、推理框架和上下文长度共同决定本地体验。量化可以降低部分资源需求，但也可能改变输出质量与兼容性，需要单独验证。'],
        bullets: ['核对官方仓库与文件校验信息。', '阅读实际许可证及附加条款。', '记录推理框架、驱动与依赖版本。', '用目标任务测试质量，而不只确认能启动。'],
      },
      {
        heading: '把能力结论绑定测试条件',
        paragraphs: ['模型版本、量化方式和采样参数都可能改变结果。写文章或做选型时，应同时保留这些条件，避免把一次演示写成稳定能力承诺。'],
      },
    ],
  },
  {
    slug: 'vector-benchmark-methodology',
    category: 'teardown',
    title: '向量数据库实测怎样避免误导：数据规模、预热、并发与指标设计',
    excerpt: '真实运行只是起点。把数据、召回、尾部延迟和原始样本一起公开，测试才有解释力。',
    archivedAt: '2026-12-19',
    readingTime: 10,
    tags: ['Milvus', 'HNSW', '基准测试'],
    cover: '/images/content/vector-benchmark.png',
    featured: true,
    relatedExperiment: 'milvus-benchmark-methodology',
    sections: [
      {
        heading: '一句“快两倍”还不够',
        paragraphs: ['测试至少要公开向量维度、数据分布、TopK、过滤条件、预热方式和并发模型。尤其在比较 FLAT 与 HNSW 时，必须同时报告召回，否则可能是在比较两种不同质量的结果。'],
      },
      {
        heading: '本轮实测看到什么',
        paragraphs: ['在 Windows、PyMilvus 3.0.2 与 Milvus Lite 3.2.2 环境中，20,000 条随机向量的 HNSW 热态 P50 低于 FLAT，但 Recall@50 只有 43.70%～46.32%。若业务门槛是 95%，这组参数不能直接采用。'],
        bullets: ['独立预热查询不计入热态结果。', '每轮更换查询集并交替索引执行顺序。', '保留所有轮次，不删除不符合预期的数据。', '同时观察 P50、P95、吞吐与召回。'],
      },
      {
        heading: '不要把本地结果外推成生产容量',
        paragraphs: ['本轮并发来自同一进程内共享客户端的只读查询，不包含网络、服务端排队和并发写入。结果可以说明实验方法，却不能代表其他部署形态的生产上限。完整脚本和原始 JSON 已放入 DS-EXP-001。'],
      },
    ],
  },
  {
    slug: 'schema-rag-field-manual',
    category: 'teardown',
    title: '几百张表的 Schema 为什么不能全塞给大模型：检索与验证实战',
    excerpt: '用 300 张模拟表演示业务域路由、候选表检索和 SQL 复核，把找表从生成环节中拆出来。',
    archivedAt: '2026-12-19',
    readingTime: 9,
    tags: ['Schema RAG', 'Text-to-SQL', 'Chroma'],
    cover: '/images/content/schema-rag.png',
    featured: false,
    relatedExperiment: 'schema-rag-demo',
    sections: [
      {
        heading: '表越多，越像元数据检索问题',
        paragraphs: ['全量放入 Schema 会带来上下文干扰、重复输入成本和权限暴露。更关键的是，它没有解决业务口径：订单金额、实收金额和结算金额可能对应完全不同的表与过滤条件。'],
      },
      {
        heading: '把链路拆成可检查的步骤',
        paragraphs: ['演示先根据问题路由业务域，再检索表文档，检查必要表是否齐全，最后使用人工复核 SQL 在 SQLite 样例数据上核对结果。这样可以明确失败发生在哪一步。'],
        bullets: ['表文档包含描述、业务同义词、字段与关联关系。', '先过滤可访问的业务域，再做相似度检索。', '缺少必要表时停止生成与执行。', '用真实或样例查询验证状态过滤与日期分区。'],
      },
      {
        heading: '演示之外还需要什么',
        paragraphs: ['生产落地还需要权限继承、元数据更新、评估集、审计和人工确认。DS-EXP-002 保存了演示代码与依赖说明，但不把它包装成通用准确率结论。'],
      },
    ],
  },
  {
    slug: 'ai-career-growth',
    category: 'anti-anxiety',
    title: 'AI 不会取代你，但会用 AI 的人会：把注意力放回可积累的能力',
    excerpt: '与其被每一次模型发布推着走，不如拆开可控与不可控，把 AI 变成完成真实工作的能力。',
    archivedAt: '2026-12-19',
    readingTime: 6,
    tags: ['反焦虑', '职业成长', 'AI 协作'],
    cover: '/images/content/anti-anxiety.png',
    featured: true,
    sections: [
      {
        heading: '先停止比较更新速度',
        paragraphs: ['个人不可能比模型厂商更快地发布新能力，也没有必要追完每一次更新。更新速度是企业的竞争指标，不是你的学习 KPI。真正影响工作的，是能否把问题定义清楚、把结果验证明白，并把方法沉淀下来。', '“会用 AI”也不是记住更多提示词，而是知道什么任务适合交给它、什么信息必须提供、什么结果不能直接相信。'],
      },
      {
        heading: '把不可控和可控分开',
        paragraphs: ['大环境、招聘周期和下一代模型何时发布，都不由个人决定。你可以控制的是今天选择哪个真实问题、完成哪次练习、留下哪份可复用资产。'],
        bullets: ['少收藏一个“必学清单”，多完成一个真实任务。', '少问工具会不会取代岗位，多检查自己最耗时的工作能否被拆解。', '少展示一次漂亮演示，多保留一次失败原因和验证记录。'],
      },
      {
        heading: '让 AI 成为杠杆，而不是评价标准',
        paragraphs: ['可以从一项重复工作开始：让 AI 生成初稿，由你核对事实；让 AI 辅助写代码，由你确认业务逻辑和测试；让 AI 整理资料，由你决定结论。每完成一次，就把有效流程保存下来。', '这些能复用的判断、流程和作品，比短暂的新工具新鲜感更值得积累。大环境改变不了，但你可以改变今天完成什么，以及明天不必再从头做什么。'],
      },
    ],
  },
];

export function getArticlesByCategory(category: CategorySlug) {
  return articles.filter((article) => article.category === category);
}

export function getArticleUrl(article: Article) {
  return `/${article.category}/${article.slug}/`;
}
