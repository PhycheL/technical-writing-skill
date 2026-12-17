#!/usr/bin/env node
/**
 * 样稿写作者 C 的截图脚本：第 3、4 章的两张图。第 3.2 节是缺口文字段，不配图。
 * 用法：node shoot.mjs <原型目录> <images 目录>
 */
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { annotate, capture, clearAnnotations, launch } from '../../../../../../skills/doc-figures/scripts/shot.mjs';

const [proto_dir, image_dir] = process.argv.slice(2).map((p) => path.resolve(p));
const page_url = (name) => pathToFileURL(path.join(proto_dir, name)).href;

// 视口宽 1100：占满工作区的面板截出来宽不超过 2200 像素，放进文档字还看得清（画图 references/screenshot.md“截图怎样截”）
const { browser, page } = await launch({ width: 1100 });
try {
  await page.goto(page_url('approve.html'));
  await page.waitForTimeout(300);
  await annotate(page, {
    boxes: [
      { target: page.locator('tr').nth(1).locator('td').nth(2), label: '1', label_side: 'top' },
      { target: [page.locator('#agree'), page.locator('#reject')], label: '2', label_side: 'top' },
    ],
  });
  await capture(page, path.join(image_dir, '3-1-approve.png'), { clip: page.locator('#list') });
  await clearAnnotations(page);

  await page.goto(page_url('catalog.html'));
  await page.waitForTimeout(300);
  await annotate(page, { boxes: [{ target: page.locator('#import'), label: '1', label_side: 'right' }] });
  await capture(page, path.join(image_dir, '4-1-catalog.png'), { clip: page.locator('#list') });
  await clearAnnotations(page);
} finally {
  await browser.close();
}
console.log('C：已截 2 张');
