#!/usr/bin/env node
/**
 * 样稿写作者 B 的截图脚本：第 2 章的四张图。
 * 2-3-withdraw.png 演示只有图片的原型怎样截（from-prototype.md 第 3 节）：先把“我的申领”截成一张 2 倍的
 * 原型图，当作设计工具导出的图片；再写一个只显示它的页面，图片显示成一半宽，标注的位置用矩形给出。
 * 用法：node shoot.mjs <原型目录> <images 目录> <临时目录>
 */
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { annotate, capture, clearAnnotations, launch } from '../../../../../../skills/doc-figures/scripts/shot.mjs';

const [proto_dir, image_dir, tmp_dir] = process.argv.slice(2).map((p) => path.resolve(p));
const page_url = (name) => pathToFileURL(path.join(proto_dir, name)).href;

/** 相对于 base 左上角的矩形。 */
const relative = (box, base) => ({ x: box.x - base.x, y: box.y - base.y, width: box.width, height: box.height });

let row_rect;
let button_rect;
const proto_png = path.join(tmp_dir, 'proto-my.png');

// 视口宽 1100：占满工作区的面板截出来宽不超过 2200 像素，放进文档字还看得清（画图 references/screenshot.md“截图怎样截”）
const { browser, page } = await launch({ width: 1100 });
try {
  await page.goto(page_url('apply.html'));
  await page.waitForTimeout(300);
  await annotate(page, {
    boxes: [
      { target: page.locator('#item'), label: '1', label_side: 'right' },
      { target: page.locator('#qty'), label: '2', label_side: 'right' },
      { target: page.locator('#use'), label: '3', label_side: 'right' },
      { target: page.locator('#submit'), label: '4', label_side: 'right' },
    ],
  });
  await capture(page, path.join(image_dir, '2-1-apply-form.png'), { clip: page.locator('#form') });
  await clearAnnotations(page);

  await annotate(page, { boxes: [{ target: page.locator('#draft') }] });
  await capture(page, path.join(image_dir, '2-1-save-draft.png'), { clip: page.locator('#form') });
  await clearAnnotations(page);

  await page.goto(page_url('my.html'));
  await page.waitForTimeout(300);
  await annotate(page, {
    boxes: [{ target: [page.locator('th').nth(4), page.locator('tr').last().locator('td').nth(4)], label: '状态' }],
  });
  await capture(page, path.join(image_dir, '2-2-my-list.png'), { clip: page.locator('#list') });
  await clearAnnotations(page);

  // 当作设计工具按 2 倍导出的原型图：不加标注，不留边
  const list_box = await page.locator('#list').boundingBox();
  row_rect = relative(await page.locator('tr').nth(1).boundingBox(), list_box);
  button_rect = relative(await page.locator('#withdraw').boundingBox(), list_box);
  await capture(page, proto_png, { clip: page.locator('#list'), padding: 0 });
} finally {
  await browser.close();
}

// 只有图片的原型：页面上把原型图显示成一半宽，视口取一半宽高，倍率用缺省的 2
const png = fs.readFileSync(proto_png);
const width = png.readUInt32BE(16) / 2;
const height = png.readUInt32BE(20) / 2;
const holder = path.join(tmp_dir, 'proto-my.html');
fs.writeFileSync(holder, `<!doctype html>
<meta charset="utf-8">
<body style="margin:0"><img src="proto-my.png" style="display:block;width:${width}px"></body>
`);
const second = await launch({ width, height });
try {
  await second.page.goto(pathToFileURL(holder).href);
  await second.page.waitForTimeout(300);
  await annotate(second.page, {
    boxes: [
      { target: row_rect, label: '1', label_side: 'left' },
      { target: button_rect, label: '2', label_side: 'right' },
    ],
  });
  await capture(second.page, path.join(image_dir, '2-3-withdraw.png'));
  await clearAnnotations(second.page);
} finally {
  await second.browser.close();
}
console.log('B：已截 4 张');
