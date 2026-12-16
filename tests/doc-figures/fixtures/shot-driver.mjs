#!/usr/bin/env node
/**
 * 对照测试用的截图脚本：用给定的 shot.mjs 打开页面，照 assets/examples/shot-example.mjs 的写法标注并截图。
 * 新旧两份 shot.mjs 各跑一次，比较截出的 PNG。
 *
 * 用法：node shot-driver.mjs <shot.mjs 路径> <页面.html> <输出.png> [--plain] [--settle]
 *   --plain   不标注，截同一块区域，用来确认标注真的画上了。
 *   --settle  标注后由这里等两帧再截。只给旧的 shot.mjs 用：它的 annotate 不等标注画稳（改动 10），
 *             偶尔截到没画稳的一帧。新脚本不加，走的就是使用者照 screenshot.md 写的那条路。
 */
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const FLAG_LIST = ['--plain', '--settle'];
const plain = process.argv.includes('--plain');
const settle = process.argv.includes('--settle');
const [module_path, html_path, out_path] = process.argv.slice(2).filter((arg) => !FLAG_LIST.includes(arg));
if (!module_path || !html_path || !out_path) {
  console.error('用法：node shot-driver.mjs <shot.mjs 路径> <页面.html> <输出.png> [--plain] [--settle]');
  process.exit(2);
}
const { annotate, capture, clearAnnotations, launch } = await import(pathToFileURL(path.resolve(module_path)).href);
fs.mkdirSync(path.dirname(path.resolve(out_path)), { recursive: true });

const { browser, page } = await launch();
try {
  await page.goto(pathToFileURL(path.resolve(html_path)).href);
  await page.waitForTimeout(800);
  if (!plain) {
    await annotate(page, {
      boxes: [
        { target: page.getByRole('button', { name: '新建表单' }), label: '1' },
        { target: page.locator('tr.selected'), label: '2', label_side: 'left' },
        { target: page.locator('#history'), label: '版本历史', label_side: 'bottom' },
      ],
      arrows: [{ from: page.locator('tr.selected'), to: page.locator('#history') }],
    });
    if (settle) await page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve))));
  }
  await capture(page, path.resolve(out_path), { clip: page.locator('main') });
  await clearAnnotations(page);
} finally {
  await browser.close();
}
console.log(`已生成 ${path.resolve(out_path)}`);
