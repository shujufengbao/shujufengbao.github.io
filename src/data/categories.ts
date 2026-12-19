export type CategorySlug = 'ai-first-aid' | 'teardown' | 'tools' | 'anti-anxiety';

export interface Category {
  slug: CategorySlug;
  name: string;
  englishName: string;
  tagline: string;
  description: string;
  longDescription: string;
  index: string;
  icon: string;
}

export const categories: Category[] = [
  {
    slug: 'ai-first-aid',
    name: 'AI急救室',
    englishName: 'AI FIRST AID',
    tagline: 'AI不会取代你，但会用AI的人会',
    description: 'AI 失忆、结果失控、流程返工？先定位问题，再把工作流救回来。',
    longDescription: '这里处理 AI 真正用起来之后的麻烦：上下文丢失、交接混乱、工具误用和无法验证的结果。不神化模型，也不急着换人，先把问题拆开，找到能执行的修复步骤。',
    index: '01',
    icon: '🤖',
  },
  {
    slug: 'teardown',
    name: '拆轮子',
    englishName: 'TECH TEARDOWN',
    tagline: '拆了轮子，才不会迷路',
    description: '拆解数据架构、AI 原理与实验方法，看清每个部件为什么存在。',
    longDescription: '从向量数据库、Schema RAG 到 Agent 和元数据链路，把复杂系统拆成可以理解、可以运行、可以验证的部分。保留代码与证据，也讲清方案的适用边界。',
    index: '02',
    icon: '🔧',
  },
  {
    slug: 'tools',
    name: '工具箱',
    englishName: 'TOOLBOX',
    tagline: '你的时间很贵，工具要选对的',
    description: '不堆工具清单，只比较真实场景里的成本、门槛和选择依据。',
    longDescription: '关注模型、AI 编程工具和工程工作流到底能省下哪段时间、增加什么成本。把版本、许可证、硬件门槛与实际任务一起核对，帮助你选对，而不是装得更多。',
    index: '03',
    icon: '🛠️',
  },
  {
    slug: 'anti-anxiety',
    name: '反焦虑',
    englishName: 'ANTI-ANXIETY',
    tagline: '大环境改变不了，但你可以',
    description: '不贩卖技术焦虑，把注意力放回今天能积累的能力和能完成的事。',
    longDescription: '面对 AI 取代论、工具更新和职业不确定性，这里不提供空洞安慰。我们拆分哪些变化无法控制，哪些能力可以积累，哪些行动今天就能开始。',
    index: '04',
    icon: '💡',
  },
];

export function getCategory(slug: string) {
  return categories.find((category) => category.slug === slug);
}
