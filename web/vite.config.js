import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import fs from 'node:fs';
import path from 'node:path';

/**
 * Copies root /data/*.json into web/public/data/ before dev & build
 * so root data/ remains the single source of truth for both PPTX and Web.
 */
function syncCourseDataPlugin() {
  const copyData = () => {
    const srcDir = path.resolve(__dirname, '../data');
    const destDir = path.resolve(__dirname, 'public/data');
    if (!fs.existsSync(srcDir)) return;
    fs.mkdirSync(destDir, { recursive: true });
    for (const file of fs.readdirSync(srcDir)) {
      if (file.endsWith('.json')) {
        fs.copyFileSync(path.join(srcDir, file), path.join(destDir, file));
      }
    }
  };

  return {
    name: 'sync-course-data',
    buildStart() {
      copyData();
    },
    configureServer() {
      copyData();
    },
  };
}

export default defineConfig({
  plugins: [react(), syncCourseDataPlugin()],
  // Relative base works seamlessly on GitHub Pages regardless of repo name
  base: './',
});
