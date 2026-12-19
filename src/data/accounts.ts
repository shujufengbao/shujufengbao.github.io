export type AccountStatus = 'active' | 'migrating' | 'planned';

export interface Account {
  platform: string;
  displayName: string;
  url?: string;
  description: string;
  status: AccountStatus;
  icon: 'csdn' | 'wechat' | 'github' | 'xiaohongshu' | 'douyin';
  order: number;
  featured: boolean;
  qrImage?: string;
}

export const statusLabels: Record<AccountStatus, string> = {
  active: '已上线',
  migrating: '迁移中',
  planned: '敬请期待',
};

export const accounts: Account[] = [
  {
    platform: 'CSDN',
    displayName: '数据风暴 DataStorm',
    url: 'https://hiszm.blog.csdn.net/',
    description: '数据仓库、大数据、Python、机器学习与解决方案的技术知识库。',
    status: 'active',
    icon: 'csdn',
    order: 1,
    featured: true,
  },
  {
    platform: '公众号',
    displayName: '何止代码',
    description: '数据与 AI 的深度解释、系列文章和品牌迁移说明。',
    status: 'active',
    icon: 'wechat',
    order: 2,
    featured: true,
    qrImage: '/brand/wechat-qr.png',
  },
  {
    platform: 'GitHub',
    displayName: 'DataStorm · @shujufengbao',
    url: 'https://github.com/shujufengbao',
    description: '实验代码、模板、样例数据和复现资产。',
    status: 'active',
    icon: 'github',
    order: 3,
    featured: true,
  },
  {
    platform: '小红书',
    displayName: 'DataStorm',
    description: '数据与 AI 实验的图文决策卡。',
    status: 'planned',
    icon: 'xiaohongshu',
    order: 4,
    featured: true,
  },
  {
    platform: '抖音',
    displayName: 'DataStorm',
    description: '实测过程和单一关键发现。',
    status: 'planned',
    icon: 'douyin',
    order: 5,
    featured: true,
  },
];

export const featuredAccounts = accounts.filter((account) => account.featured);
