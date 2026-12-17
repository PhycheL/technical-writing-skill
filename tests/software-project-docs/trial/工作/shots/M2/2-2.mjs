#!/usr/bin/env node
// 手册 2.2 维修管理的截图（写作者 M2）：
//   2.2.1 报修受理：图 201 待受理的报修单（步骤 1、2），图 202 受理成功（不加标注）；
//   2.2.2 维修登记：图 203 维修中的报修单（步骤 1），图 204 填写维修情况（步骤 1～4），图 205 维修情况已登记（不加标注）。
// 用法：node 2-2.mjs <端口>，在仓库根目录下运行，端口缺省 3171。截图写到文档目录的 images/。
// 以王建国（后勤部，维修员）登录；会受理一张报修单、登记一张报修单的维修情况，开始前和截完都用 /reset 恢复数据。
// 报修单号随运行的日期平移，脚本按设备找行，不写死报修单号。
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const trial = path.resolve(here, '../../..');                    // tests/software-project-docs/trial
const root = path.resolve(trial, '../../..');                     // 仓库根目录
const shot = await import(pathToFileURL(path.join(root, 'skills/doc-figures/scripts/shot.mjs')).href);
const images = path.join(trial, '文档/images');
const port = process.argv[2] || '3171';
const base = `http://127.0.0.1:${port}`;

// 单击以后鼠标还停在原处，新页面上正好在它下面的链接会显出悬停的样子：截图前把鼠标挪到左侧导航下方的空白处
async function park(page) {
  await page.mouse.move(8, 880);
  await page.waitForTimeout(800);
}

// 工作区里的标题和列表（含两者之间的提示、标签），截时加缺省留白
function listClip(page) {
  return [page.locator('main h1'), page.locator('main table').first()];
}

await fetch(`${base}/reset`, { method: 'POST' });
// 视口宽 1320：待受理列表不折行的最窄宽度，截出的列表图宽不超过 2200 像素（画图技能 screenshot.md“截图怎样截”）
const { browser, page } = await shot.launch({ width: 1320 });
try {
  await page.goto(`${base}/login`);
  await page.selectOption('select[name=user]', 'm1');             // 王建国（后勤部），维修员
  await page.getByRole('button', { name: '登录' }).click();
  await page.waitForURL(`${base}/`);

  // 图 201：待受理的报修单。第一行是“紧急”的 100401 饮水机（孙晓雯报修），步骤 1 圈报修单号，步骤 2 圈这一行的“受理”
  await page.goto(`${base}/pending`);
  await park(page);
  const pending = page.locator('main table tbody tr', { hasText: '100401 饮水机' });
  await shot.annotate(page, {
    boxes: [
      { target: pending.locator('td').first().locator('a'), label: '1', label_side: 'right' },
      { target: pending.getByRole('button', { name: '受理' }), label: '2', label_side: 'right' },
    ],
  });
  await shot.capture(page, path.join(images, '2-2-1-pending.png'), { clip: listClip(page) });
  await shot.clearAnnotations(page);

  // 图 202：受理成功。受理 100401 饮水机这张，页面转到“维修登记”，顶部提示受理的报修单号
  await pending.getByRole('button', { name: '受理' }).click();
  await page.waitForURL(/\/tasks/);
  await park(page);
  await shot.capture(page, path.join(images, '2-2-1-accepted.png'), { clip: listClip(page) });

  // 图 203：维修中的报修单。再打开一次“维修登记”（提示只显示一次），步骤 1 圈 100102 投影仪这一行的“登记”
  await page.goto(`${base}/tasks`);
  await park(page);
  const task = page.locator('main table tbody tr', { hasText: '100102 投影仪' });
  await shot.annotate(page, {
    boxes: [{ target: task.getByRole('link', { name: '登记' }), label: '1', label_side: 'right' }],
  });
  await shot.capture(page, path.join(images, '2-2-2-in-progress.png'), { clip: listClip(page) });
  await shot.clearAnnotations(page);

  // 图 204：填写维修情况。单击“登记”打开报修单页面并转到“维修登记”，填好三项，取消输入框的焦点；步骤 1～4
  await task.getByRole('link', { name: '登记' }).click();
  await page.waitForURL(/\/report/);
  await page.fill('input[name=cause]', '滤网积灰堵塞，机内温度过高，开机后进入过热保护');
  await page.fill('textarea[name=measure]', '清洗滤网和散热风道，开机连续运行一小时，画面正常，指示灯不再闪烁');
  await page.check('input[name=result][value=已修复]');
  await page.evaluate(() => document.activeElement && document.activeElement.blur());
  await park(page);
  const result = page.locator('.field', { has: page.locator('input[name=result]') }).locator('label.opt');
  const submit = page.getByRole('button', { name: '提交维修登记' });
  await shot.annotate(page, {
    boxes: [
      { target: page.locator('input[name=cause]'), label: '1', label_side: 'right' },
      { target: page.locator('textarea[name=measure]'), label: '2', label_side: 'right' },
      { target: [result.nth(0), result.nth(1)], label: '3', label_side: 'right' },
      { target: submit, label: '4', label_side: 'right' },
    ],
  });
  // 从“维修登记”标题左上角起，右到输入框右侧 48 像素（留出标签），下到按钮下方 16 像素；截时不再加留白
  const head = await page.locator('#record').boundingBox();
  const input = await page.locator('input[name=cause]').boundingBox();
  const btn = await submit.boundingBox();
  const left = head.x - 16;
  const top = head.y - 16;
  await shot.capture(page, path.join(images, '2-2-2-record.png'), {
    clip: { x: left, y: top, width: input.x + input.width + 48 - left, height: btn.y + btn.height + 16 - top },
    padding: 0,
  });
  await shot.clearAnnotations(page);

  // 图 205：维修情况已登记。提交后页面转到“已完成”标签，顶部提示
  await submit.click();
  await page.waitForURL(/status=/);
  await park(page);
  await shot.capture(page, path.join(images, '2-2-2-done.png'), { clip: listClip(page) });
} finally {
  await page.goto(`${base}/logout`).catch(() => {});
  await browser.close();
  await fetch(`${base}/reset`, { method: 'POST' }).catch(() => {});
}
console.log('已生成 2-2-1-pending.png、2-2-1-accepted.png、2-2-2-in-progress.png、2-2-2-record.png、2-2-2-done.png');
