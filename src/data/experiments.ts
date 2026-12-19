export type ExperimentStatus = 'completed' | 'iterating' | 'validating';

export interface Experiment {
  id: string;
  slug: string;
  title: string;
  summary: string;
  status: ExperimentStatus;
  statusLabel: string;
  date: string;
  topic: string;
  question: string;
  method: string[];
  findings: string[];
  limits: string[];
  cover: string;
  assetPath: string;
  featured: boolean;
}

export const experiments: Experiment[] = [
  {
    id: 'DS-EXP-001',
    slug: 'milvus-benchmark-methodology',
    title: '向量数据库基准测试：速度之外，还要核对召回与并发',
    summary: '在 Windows 与 Milvus Lite 环境中，对 1,000／20,000 条随机向量比较 FLAT 与 HNSW，保留逐次查询原始数据。',
    status: 'completed',
    statusLabel: '已完成本轮实测',
    date: '2026-11-14',
    topic: '向量数据库 · 性能方法',
    question: '一份向量数据库测试，需要公开哪些条件，才能避免把局部数字误读成生产结论？',
    method: [
      '使用 128 维随机归一化向量，固定随机种子 20261114，比较 1,000 与 20,000 条两种规模。',
      '将启动后前 20 次查询与独立预热、三轮热态查询分开，交替两种索引的执行顺序。',
      '以 FLAT 精确结果为基线计算 HNSW Recall@50，并记录 1／2／4 线程只读查询的延迟与吞吐。',
    ],
    findings: [
      '20,000 条数据时，HNSW 三轮热态 P50 为 19.86～22.32ms，低于 FLAT 的 34.49～36.30ms。',
      '同组 HNSW 参数在 20,000 条数据上的 Recall@50 仅为 43.70%～46.32%，不能只报告速度优势。',
      '线程从 1 增至 4 没有带来线性吞吐增长，P95 反而明显上升；该现象只适用于本次本地环境。',
    ],
    limits: [
      '随机向量不代表真实业务 Embedding 的语义质量。',
      'Milvus Lite 本地结果不能外推到 Standalone、Distributed 或云服务。',
      '每批 100 次查询得到的 P99 仅作探索性观察，不能用于验证生产 SLO。',
    ],
    cover: '/images/experiments/milvus-scale-recall.png',
    assetPath: 'experiments/DS-EXP-001',
    featured: true,
  },
  {
    id: 'DS-EXP-002',
    slug: 'schema-rag-demo',
    title: '300 张模拟表的 Schema RAG：先找表，再生成 SQL',
    summary: '用 Chroma、FastEmbed 与 SQLite 演示业务域过滤、表检索、必要表检查和查询结果复核。',
    status: 'completed',
    statusLabel: '演示代码已归档',
    date: '2026-11-18',
    topic: 'Text-to-SQL · 元数据检索',
    question: '面对数百张表，如何把全量 Schema 输入改造成可控、可检查的检索流程？',
    method: [
      '构造 300 张模拟表，其中包含支付流水、退款流水和支付渠道维表等核心业务表。',
      '先按自然语言问题路由业务域，再在域内向量检索候选表，避免跨域干扰。',
      '检查必要表是否齐全，使用人工复核 SQL 在 SQLite 样例数据上验证支付与退款口径。',
    ],
    findings: [
      '找表、理解业务口径和生成 SQL 是三个独立环节，SQL 能执行不等于结果正确。',
      '业务域过滤与必要表检查能在生成前暴露缺表问题，避免模型自由补全不存在的 Schema。',
      '向量检索只是元数据链路的一环，权限、指标语义与结果验证仍需独立设计。',
    ],
    limits: [
      '这是模拟数据上的教学演示，不是企业生产数仓的准确率或性能评估。',
      '人工复核 SQL 用于验证演示链路，不代表通用大模型生成质量。',
      '实际落地还需接入真实权限、元数据更新、评估集和查询审计。',
    ],
    cover: '/images/experiments/schema-rag-architecture.png',
    assetPath: 'experiments/DS-EXP-002',
    featured: true,
  },
  {
    id: 'DS-EXP-003',
    slug: 'verified-content-workflow',
    title: '可核验内容工作流：把选题、实测与交付连成一条链路',
    summary: '基于现有 tech-blog-workflow，验证面向数据与 AI 创作者的内容生产与实验交付工具。',
    status: 'validating',
    statusLabel: '产品方向验证中',
    date: '2026-12-17',
    topic: '副业产品 · 内容工作流',
    question: '能否把分散的选题、资料核验、实测、配图与交付检查，做成创作者真正愿意复用的产品？',
    method: [
      '以已有跨智能体 Skill 为原型，先验证“找选题”和“确认后生成”两条核心指令。',
      '记录每轮使用中仍需人工判断的环节，包括来源核验、观点取舍、实验执行和视觉检查。',
      '通过真实使用反馈判断应优先改进模板、校验工具、实验资产管理还是交付流程。',
    ],
    findings: [
      '当前已有可复用流程、安装脚本、结构自检、文章校验与分享包校验能力。',
      '“流程完整”不等于可以脱离人独立运行，事实判断与发布责任仍由作者承担。',
      '是否形成可付费产品、目标用户是否足够明确，仍需要真实反馈验证。',
    ],
    limits: [
      '尚未得出产品市场匹配、收入或稳定提效结论。',
      '本地静态校验不能代替浏览器检查、真实实验和人工事实复核。',
      '当前重点是验证问题与使用价值，不预设产品一定成立。',
    ],
    cover: '/images/experiments/content-workflow.png',
    assetPath: 'experiments/DS-EXP-003',
    featured: false,
  },
];

export const featuredExperiments = experiments.filter((experiment) => experiment.featured);
