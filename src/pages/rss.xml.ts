import rss from '@astrojs/rss';
import type { APIRoute } from 'astro';
import { articles, getArticleUrl } from '../data/content';
import { getCategory } from '../data/categories';
import { site } from '../data/site';

export const GET: APIRoute = () => {
  return rss({
    title: 'DataStorm｜数据风暴',
    description: site.shortDescription,
    site: site.url,
    items: articles.map((article) => ({
      title: article.title,
      description: article.excerpt,
      link: getArticleUrl(article),
      pubDate: new Date(`${article.archivedAt}T00:00:00+08:00`),
      categories: [getCategory(article.category)?.name ?? article.category, ...article.tags],
    })),
    customData: '<language>zh-CN</language>',
  });
};
