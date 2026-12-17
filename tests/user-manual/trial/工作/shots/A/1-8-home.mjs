#!/usr/bin/env node
/**
 * 1.8 主界面布局的截图：图 102 管理员的首页。
 *
 * 演示情形照底稿第 6 节第 3 条：登录页选“郑佳怡”，用管理员的首页（导航最全）。第 1 章在借还各节之前，
 * 恢复初始数据后不用重放别的操作（底稿第 6 节第 5 条）。讲整体布局，截整个视口；视口宽 1100、高 600，
 * 放进 Word 后字不至于太小（底稿第 7 节第 4 条，第 9 步审阅后改）。这个宽度下首页的四项排成两行，照实截。
 * 红框圈出顶栏、左侧导航、工作区三个区域，红字写区域名，与 1.8 节的区域列表一致。
 * 画面与手册正文不一致时（顶栏、导航、首页事项不对），报错退出，不出图。
 *
 * 区域名的位置：左侧导航、工作区互相贴着、又贴着视口的边，框外没有地方放标签，区域名放进框内左上角
 * （label_side 'inside'）。顶栏左边是系统名称，右边是姓名和“退出”，框内的标签放在哪个角（label_corner）都压字，
 * 而标签要放在不遮挡关键文字的地方（画图 references/screenshot.md“标注怎样用”）：顶栏圈出系统名称，
 * 区域名标在它右边的空白处。
 *
 * 用法：先在 app/ 下运行 PORT=3220 node server.js，再运行 node 1-8-home.mjs。
 * 实例不在 3220 端口时，用环境变量 BASE_URL 指定，如 BASE_URL=http://127.0.0.1:3221。
 * 截图缺省写进成稿目录的 images/；要写到别处时，用环境变量 IMAGE_DIR 指定。
 */
import { fileURLToPath } from 'node:url';
import { annotate, capture, clearAnnotations, launch } from '../../../../../../skills/doc-figures/scripts/shot.mjs';

const BASE_URL = process.env.BASE_URL || 'http://127.0.0.1:3220';
const IMAGE_DIR = process.env.IMAGE_DIR || fileURLToPath(new URL('../../../成稿/images', import.meta.url));
const OUT = `${IMAGE_DIR}/1-8-admin-home.png`;
/** 视口：整屏图宽 1100、高 600 左右（底稿第 7 节第 4 条） */
const VIEWPORT = { width: 1100, height: 600 };

/**
 * 核对一段文字，与预期不同时报错。
 * @param {string} where 位置
 * @param {string} actual 画面上的文字
 * @param {string} expected 手册正文写的文字
 */
function expectText(where, actual, expected) {
  if (actual !== expected) throw new Error(`${where}是“${actual}”，手册正文写的是“${expected}”`);
}

const reset = await fetch(`${BASE_URL}/reset`, { method: 'POST' });
if (!reset.ok) throw new Error(`恢复初始数据失败：${reset.status}`);

const { browser, page } = await launch(VIEWPORT);
try {
  // 登录：郑佳怡（管理员）
  await page.goto(`${BASE_URL}/login`);
  await page.locator('form.login select').selectOption({ label: '郑佳怡' });
  await page.getByRole('button', { name: '登录' }).click();
  await page.waitForSelector('h1:text-is("首页")');
  // 鼠标移到左侧导航下方的空白处，画面上没有悬停的样子
  await page.mouse.move(90, VIEWPORT.height - 20);
  await page.waitForTimeout(800);

  const header = page.locator('header.top');
  const nav = page.locator('nav.side');
  const main = page.locator('main.work');
  expectText('顶栏左侧', (await header.locator('.brand').innerText()).trim(), '图书角借还登记');
  expectText('顶栏右侧', (await header.locator('.who').innerText()).replace(/\s+/g, ''), '郑佳怡（管理员）退出');
  expectText('左侧导航', (await nav.locator('a').allInnerTexts()).join('、'), '首页、找书、借阅记录、图书管理、借阅规则');
  expectText('左侧导航突出显示的一项', (await nav.locator('a.on').innerText()).trim(), '首页');
  expectText('首页的事项', (await main.locator('.card b').allInnerTexts()).join('、'), '找书、借阅记录、图书管理、借阅规则');

  // 左侧导航、工作区的框贴着区域的边（padding 0），区域名在框内左上角；顶栏圈出系统名称，区域名在它右边
  await annotate(page, {
    boxes: [
      { target: header.locator('.brand'), label: '顶栏', label_side: 'right' },
      { target: nav, padding: 0, label: '左侧导航', label_side: 'inside' },
      { target: main, padding: 0, label: '工作区', label_side: 'inside' },
    ],
  });
  await capture(page, OUT);
  await clearAnnotations(page);
} finally {
  await browser.close();
}
console.log(`已生成 ${OUT}`);
