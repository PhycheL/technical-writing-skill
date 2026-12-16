#!/usr/bin/env node
/**
 * 截图标注的例子：打开同目录的 shot-example.html，圈出按钮并标步骤号，圈出面板并标区域名，
 * 画一个从选中行指向面板的箭头，再按区域裁剪截图。照着它写自己的截图脚本。
 *
 * 用法：node shot-example.mjs [输出.png]，缺省写到系统临时目录下的 shot-example.png。
 */
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { annotate, capture, clearAnnotations, launch } from '../../scripts/shot.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const out_path = path.resolve(process.argv[2] || path.join(os.tmpdir(), 'shot-example.png'));

const { browser, page } = await launch();
try {
  await page.goto(pathToFileURL(path.join(here, 'shot-example.html')).href);
  await page.waitForTimeout(800);
  await annotate(page, {
    boxes: [
      { target: page.getByRole('button', { name: '新建表单' }), label: '1' },
      { target: page.locator('tr.selected'), label: '2', label_side: 'left' },
      { target: page.locator('#history'), label: '版本历史', label_side: 'bottom' },
    ],
    arrows: [{ from: page.locator('tr.selected'), to: page.locator('#history') }],
  });
  await capture(page, out_path, { clip: page.locator('main') });
  await clearAnnotations(page);
} finally {
  await browser.close();
}
console.log(`已生成 ${out_path}`);
