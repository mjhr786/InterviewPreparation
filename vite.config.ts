import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// VITE_BASE lets the same build run on GitHub Pages (/<repo>/) or Cloudflare Pages (/).
export default defineConfig({
  base: process.env.VITE_BASE ?? './',
  plugins: [react()],
  server: { host: true },
});
