/**
 * Copy monaco-editor AMD build into frontend/static/vendor/monaco
 * so the IDE works fully offline (no jsDelivr).
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, '..');
const src = path.join(root, 'node_modules', 'monaco-editor', 'min', 'vs');
const dest = path.join(root, 'frontend', 'static', 'vendor', 'monaco', 'vs');

function copyDir(from, to) {
  fs.mkdirSync(to, { recursive: true });
  for (const entry of fs.readdirSync(from, { withFileTypes: true })) {
    const a = path.join(from, entry.name);
    const b = path.join(to, entry.name);
    if (entry.isDirectory()) copyDir(a, b);
    else fs.copyFileSync(a, b);
  }
}

if (!fs.existsSync(src)) {
  console.error('monaco-editor not installed. Run: npm install monaco-editor@0.45.0 --save-dev');
  process.exit(1);
}

copyDir(src, dest);
console.log(`Vendored Monaco → ${path.relative(root, dest)}`);
