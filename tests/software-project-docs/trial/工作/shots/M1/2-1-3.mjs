#!/usr/bin/env node
// 手册 2.1.3 维修评价的截图：图 107 填好的“维修评价”（步骤 1～3），图 108 提交评价后的报修单页面（不加标注）。
// 用法：node 2-1-3.mjs <端口>。截图写到文档目录的 images/。会提交一条评价，截完用 /reset 恢复数据。
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const trial = path.resolve(here, '../../..');                    // tests/software-project-docs/trial
const root = path.resolve(trial, '../../..');                     // 仓库根目录
const shot = await import(pathToFileURL(path.join(root, 'skills/doc-figures/scripts/shot.mjs')).href);
const images = path.join(trial, '文档/images');
const port = process.argv[2] || '3161';
const base = `http://127.0.0.1:${port}`;

// 页面内容只占工作区左边一栏：从工作区左边往里 16 像素起，到各表格最右边再加 16 像素。
// 画面上有提示条时，提示条占满工作区的宽度，裁剪区放宽到提示条的右边，提示条截完整
async function column(page, top, bottom) {
  const main = await page.locator('main').boundingBox();
  let right = 0;
  for (const t of await page.locator('main table, main .flash').all()) {
    const b = await t.boundingBox();
    right = Math.max(right, b.x + b.width);
  }
  return { x: main.x + 16, y: top, width: right + 16 - main.x - 16, height: bottom - top };
}

// 报修单页面比缺省视口高，加高到整页都在视口里，单击“评价”后页面不必滚动；
// 视口宽 1280：提示条占满工作区，截出的图宽不超过 2200 像素（画图技能 screenshot.md“截图怎样截”）
const { browser, page } = await shot.launch({ width: 1280, height: 1400 });
try {
  await page.goto(`${base}/login`);
  await page.selectOption('select[name=user]', 'u2');            // 周海峰（财务部），报修人
  await page.getByRole('button', { name: '登录' }).click();
  await page.waitForURL(`${base}/`);
  await page.getByRole('navigation').getByRole('link', { name: '报修查询' }).click();
  await page.waitForURL(/\/mine/);

  // 图 107：列表里已完成、未评价的那一行（数据文件里 id 为 2，当天运行时号为 20261209001）单击“评价”，在“维修评价”里选“满意”、填意见。
  // 号随运行日期平移，按有“评价”的行取，不写死
  const row = page.locator('main table tbody tr', { has: page.getByRole('link', { name: '评价' }) });
  await row.getByRole('link', { name: '评价' }).click();
  await page.waitForURL(/\/report\?id=.*#rate/);
  await page.check('input[name=rating][value=满意]');
  await page.fill('input[name=comment]', '第二天上午就修好了');
  await page.evaluate(() => document.activeElement && document.activeElement.blur());
  await page.mouse.move(1270, 1390);                             // 鼠标停在空白处，不留悬停效果
  await page.waitForTimeout(800);
  const rating = page.locator('.field', { has: page.locator('input[name=rating]') }).locator('label.opt');
  const submit = page.getByRole('button', { name: '提交评价' });
  await shot.annotate(page, {
    boxes: [
      { target: [rating.nth(0), rating.nth(2)], label: '1', label_side: 'right' },
      { target: page.locator('input[name=comment]'), label: '2', label_side: 'right' },
      { target: submit, label: '3', label_side: 'right' },
    ],
  });
  const record = await page.locator('main h2', { hasText: '维修情况' }).boundingBox();
  const button = await submit.boundingBox();
  await shot.capture(page, path.join(images, '2-1-3-rate.png'),
    { clip: await column(page, record.y - 16, button.y + button.height + 16), padding: 0 });
  await shot.clearAnnotations(page);

  // 图 108：单击“提交评价”后回到这张报修单的页面，从标题截到“维修评价”，宽到提示条的右边；
  // “处理记录”不截进来，正文引用图 109 里“处理记录”的评价那一行
  await submit.click();
  await page.waitForURL(/\/report\?id=\d+$/);
  await page.mouse.move(1270, 1390);
  await page.waitForTimeout(800);
  const title = await page.locator('main h1').boundingBox();
  const rated = await page.locator('main h2', { hasText: '维修评价' }).locator('xpath=following-sibling::table[1]').boundingBox();
  await shot.capture(page, path.join(images, '2-1-3-rated.png'),
    { clip: await column(page, title.y - 16, rated.y + rated.height + 16), padding: 0 });
} finally {
  await page.goto(`${base}/logout`).catch(() => {});
  await browser.close();
  await fetch(`${base}/reset`, { method: 'POST' }).catch(() => {});
}
console.log('已生成 2-1-3-rate.png、2-1-3-rated.png');
