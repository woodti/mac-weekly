import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://woodui.com',
  base: '/weekly',
  trailingSlash: 'always',
  output: 'static',
  build: { assets: '_astro' },
});
