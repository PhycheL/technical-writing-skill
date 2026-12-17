#!/usr/bin/env node
/**
 * 样稿的原型截图脚本：打开同目录的三个原型页面，各截 main 一块，写成分系统图目录里的 ui- 图。
 *
 * 用法：node shot.mjs <画图>/scripts/shot.mjs <图目录>
 */
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const [shot_path, out_dir] = process.argv.slice(2);
if (!shot_path || !out_dir) {
  console.error('用法：node shot.mjs <画图>/scripts/shot.mjs <图目录>');
  process.exit(2);
}
const { launch, capture } = await import(pathToFileURL(path.resolve(shot_path)).href);
const here = path.dirname(fileURLToPath(import.meta.url));
const pages = [
  ['register.html', 'ui-s1-register.png'],
  ['import.html', 'ui-s1-import.png'],
  ['borrow.html', 'ui-s1-borrow.png'],
];

const { browser, page } = await launch({ width: 960, height: 640, scale: 2 });
try {
  for (const [html, png] of pages) {
    await page.goto(pathToFileURL(path.join(here, html)).href);
    await page.waitForTimeout(200);
    const out_path = path.resolve(out_dir, png);
    await capture(page, out_path, { clip: page.locator('main') });
    console.log(`已生成 ${out_path}`);
  }
} finally {
  await browser.close();
}
