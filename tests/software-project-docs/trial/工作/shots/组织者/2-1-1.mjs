#!/usr/bin/env node
// 手册样例 2.1.1 报修登记的截图：图 1 填写报修（步骤 1～5），图 2 提交后的报修查询（不加标注）。
// 用法：node 2-1-1.mjs <端口>。截图写到文档目录的 images/。会提交一张报修单，截完用 /reset 恢复数据。
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const trial = path.resolve(here, '../../..');                    // tests/software-project-docs/trial
const root = path.resolve(trial, '../../..');                     // 仓库根目录
const shot = await import(pathToFileURL(path.join(root, 'skills/doc-figures/scripts/shot.mjs')).href);
const images = path.join(trial, '文档/images');
const port = process.argv[2] || '3150';
const base = `http://127.0.0.1:${port}`;

// 视口坐标的矩形：从工作区左上角往里 16 像素起，到 right、bottom；截时不再加留白
async function rect(page, right, bottom) {
  const m = await page.locator('main').boundingBox();
  return { x: m.x + 16, y: m.y + 8, width: right - m.x - 16, height: bottom - m.y - 8 };
}

// 视口宽 1320：列表不折行的最窄宽度，截出的列表图宽不超过 2200 像素（画图技能 screenshot.md“截图怎样截”）
const { browser, page } = await shot.launch({ width: 1320 });
try {
  await page.goto(`${base}/login`);
  await page.selectOption('select[name=user]', 'u3');            // 孙晓雯（人事部），报修人
  await page.getByRole('button', { name: '登录' }).click();
  await page.goto(`${base}/new`);
  await page.selectOption('select[name=device]', '100326');      // 台式电脑（4 楼人事部办公室）
  await page.fill('textarea[name=symptom]', '开机后屏幕蓝屏，重启后还是蓝屏');
  await page.evaluate(() => document.activeElement && document.activeElement.blur());
  await page.waitForTimeout(800);

  const urgency = page.locator('.field', { has: page.locator('input[name=urgency]') }).locator('label.opt');
  await shot.annotate(page, {
    boxes: [
      { target: page.locator('select[name=device]'), label: '1', label_side: 'right' },
      { target: page.locator('textarea[name=symptom]'), label: '2', label_side: 'right' },
      { target: [urgency.nth(0), urgency.nth(1)], label: '3', label_side: 'right' },
      { target: page.locator('input[name=phone]'), label: '4', label_side: 'right' },
      { target: page.getByRole('button', { name: '提交报修' }), label: '5', label_side: 'right' },
    ],
  });
  const sel = await page.locator('select[name=device]').boundingBox();
  const btn = await page.getByRole('button', { name: '提交报修' }).boundingBox();
  await shot.capture(page, path.join(images, '2-1-1-new-report.png'), { clip: await rect(page, sel.x + sel.width + 48, btn.y + btn.height + 16), padding: 0 });
  await shot.clearAnnotations(page);

  await page.getByRole('button', { name: '提交报修' }).click();
  await page.waitForURL(/\/mine/);
  await page.waitForTimeout(800);
  await shot.capture(page, path.join(images, '2-1-1-submitted.png'), { clip: [page.locator('main h1'), page.locator('main table')] });
} finally {
  await page.goto(`${base}/logout`).catch(() => {});
  await browser.close();
  await fetch(`${base}/reset`, { method: 'POST' }).catch(() => {});
}
console.log('已生成 2-1-1-new-report.png、2-1-1-submitted.png');
