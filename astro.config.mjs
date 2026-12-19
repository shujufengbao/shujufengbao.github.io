import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

export default defineConfig({
  site: 'https://shujufengbao.github.io',
  base: '/',
  trailingSlash: 'always',
  integrations: [sitemap()],
  redirects: {
    '/insights': '/teardown/',
    '/insights/warehouse-retrieval-selection': '/teardown/warehouse-retrieval-selection/',
    '/insights/customer-service-vector-storage': '/teardown/customer-service-vector-storage/',
    '/ai': '/ai-first-aid/',
    '/ai/prompt-skill-mcp-agent': '/teardown/prompt-skill-mcp-agent/',
    '/ai/kimi-open-weight-checklist': '/tools/kimi-open-weight-checklist/',
    '/lab': '/teardown/',
    '/lab/vector-benchmark-methodology': '/teardown/vector-benchmark-methodology/',
    '/lab/schema-rag-field-manual': '/teardown/schema-rag-field-manual/',
  },
});
