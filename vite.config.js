import { defineConfig } from 'vite';
export default defineConfig({ base: './', server: { watch: { ignored: ['**/.claude/**'] } }, plugins: [{ name: 'no-crossorigin', transformIndexHtml: { order: 'post', handler: (h) => h.replaceAll(' crossorigin', '') } }], build: { target: 'es2022', assetsInlineLimit: 0, chunkSizeWarningLimit: 1200, modulePreload: { polyfill: false } } });
