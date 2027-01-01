import type { MetadataRoute } from 'next';
import { siteConfig } from '@/lib/site';

const contentSignal = 'ai-train=yes, search=yes, ai-input=yes';

export default function robots(): MetadataRoute.Robots {
  return {
    // A blanket allow includes search engines and AI search crawlers; the
    // named rules make that intent clear to crawler operators and reviewers.
    // Named groups do not inherit from *, so repeat Content-Signal on both.
    rules: [
      {
        userAgent: '*',
        allow: '/',
        other: { 'Content-Signal': contentSignal },
      },
      {
        userAgent: [
          'Googlebot',
          'Bingbot',
          'Google-Extended',
          'OAI-SearchBot',
          'GPTBot',
          'ChatGPT-User',
          'ClaudeBot',
          'Claude-SearchBot',
          'PerplexityBot',
          'Applebot-Extended',
          'CCBot',
        ],
        allow: '/',
        other: { 'Content-Signal': contentSignal },
      },
    ],
    sitemap: `${siteConfig.url}/sitemap.xml`,
    host: siteConfig.url,
  };
}
