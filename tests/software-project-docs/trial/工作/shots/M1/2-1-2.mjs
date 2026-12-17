#!/usr/bin/env node
// 手册 2.1.2 报修查询的截图：图 105 按状态筛选后的列表（步骤 1～3），图 106 报修单的内容、图 109 维修情况和处理记录（报修单页面的上下两部分，不加标注）。
// 用法：node 2-1-2.mjs <端口>。截图写到文档目录的 images/。不改数据。
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const trial = path.resolve(here, '../../..');                    // tests/software-project-docs/trial
const root = path.resolve(trial, '../../..');                     // 仓库根目录
const shot = await import(pathToFileURL(path.join(root, 'skills/doc-figures/scripts/shot.mjs')).href);
const images = path.join(trial, '文档/images');
const port = process.argv[2] || '3161';
const base = `http://127.0.0.1:${port}`;

// 报修单页面比缺省视口高，加高到整页都在视口里；
// 视口宽 1320：列表不折行的最窄宽度，截出的列表图宽不超过 2200 像素（画图技能 screenshot.md“截图怎样截”）
const { browser, page } = await shot.launch({ width: 1320, height: 1400 });
try {
  await page.goto(`${base}/login`);
  await page.selectOption('select[name=user]', 'u1');            // 李文静（行政部），报修人
  await page.getByRole('button', { name: '登录' }).click();
  await page.waitForURL(`${base}/`);

  // 图 105：“报修查询”里“状态”选“已完成”，单击“查询”后的列表
  await page.getByRole('navigation').getByRole('link', { name: '报修查询' }).click();
  await page.waitForURL(/\/mine/);
  await page.selectOption('select[name=status]', '已完成');
  await page.getByRole('button', { name: '查询' }).click();
  await page.waitForURL(/status=/);
  await page.mouse.move(1310, 1390);                             // 鼠标停在空白处，不留悬停效果
  await page.waitForTimeout(800);
  // 李文静已完成的报修单只有一张（数据文件里 id 为 1，当天运行时号为 20261207001）；号随运行日期平移，按行取，不写死
  const no = page.locator('main table tbody tr').first().getByRole('link').first();
  await shot.annotate(page, {
    boxes: [
      { target: page.locator('select[name=status]'), label: '1', label_side: 'top' },
      { target: page.getByRole('button', { name: '查询' }), label: '2', label_side: 'right' },
      { target: no, label: '3', label_side: 'right' },
    ],
  });
  await shot.capture(page, path.join(images, '2-1-2-list.png'), { clip: [page.locator('main h1'), page.locator('main table')] });
  await shot.clearAnnotations(page);

  // 单击这张报修单的报修单号打开的报修单页面（已完成、已评价）。整页按排版宽折算超过一页，拆成上下两张：
  // 图 106 从标题截到报修单内容的表格；图 109 从“维修情况”截到“返回列表”
  await no.click();
  await page.waitForURL(/\/report\?id=/);
  await page.mouse.move(1310, 1390);
  await page.waitForTimeout(800);
  const main = await page.locator('main').boundingBox();
  const title = await page.locator('main h1').boundingBox();
  const info = await page.locator('main table').first().boundingBox();
  const handling = await page.locator('main h2', { hasText: '维修情况' }).boundingBox();
  const back = await page.locator('main p.back').boundingBox();
  let right = 0;                                                  // 各表格最右边：页面内容只占工作区左边一栏
  for (const t of await page.locator('main table').all()) {
    const b = await t.boundingBox();
    right = Math.max(right, b.x + b.width);
  }
  const left = main.x + 16;
  await shot.capture(page, path.join(images, '2-1-2-report.png'), {
    clip: { x: left, y: title.y - 16, width: right + 16 - left, height: info.y + info.height + 16 - title.y + 16 },
    padding: 0,
  });
  await shot.capture(page, path.join(images, '2-1-2-handling.png'), {
    clip: { x: left, y: handling.y - 16, width: right + 16 - left, height: back.y + back.height + 16 - handling.y + 16 },
    padding: 0,
  });
} finally {
  await page.goto(`${base}/logout`).catch(() => {});
  await browser.close();
}
console.log('已生成 2-1-2-list.png、2-1-2-report.png、2-1-2-handling.png');
