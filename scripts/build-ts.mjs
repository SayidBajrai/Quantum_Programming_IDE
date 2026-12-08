import * as esbuild from 'esbuild';
import { readdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, '..');
const srcDir = path.join(root, 'frontend', 'src');
const outDir = path.join(root, 'frontend', 'static', 'js');
const watch = process.argv.includes('--watch');

const entries = (await readdir(srcDir))
  .filter((name) => name.endsWith('.ts') && !name.endsWith('.d.ts'))
  .map((name) => path.join(srcDir, name));

if (entries.length === 0) {
  console.error('No TypeScript entry files found in frontend/src');
  process.exit(1);
}

/** @type {import('esbuild').BuildOptions} */
const options = {
  entryPoints: entries,
  outdir: outDir,
  outExtension: { '.js': '.js' },
  bundle: false,
  format: 'esm',
  platform: 'browser',
  target: ['es2020'],
  charset: 'utf8',
  sourcemap: watch,
  logLevel: 'info',
  // Keep classic <script> compatibility: strip types only, no import/export rewrite.
  // Sources must not use import/export (except type-only in .d.ts).
};

if (watch) {
  const ctx = await esbuild.context(options);
  await ctx.watch();
  console.log(`Watching ${entries.length} TypeScript files → ${path.relative(root, outDir)}`);
} else {
  await esbuild.build(options);
  console.log(`Built ${entries.length} files → ${path.relative(root, outDir)}`);
}
