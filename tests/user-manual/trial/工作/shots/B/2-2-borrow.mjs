#!/usr/bin/env node
/**
 * 2.2 借书登记的截图：图 201 借书登记页、图 202 达到每人同时借阅的上限。
 *
 * 演示情形照底稿第 6 节第 3 条：刘晓婷借《写给新人的需求笔记》，借出日期 2026-12-17，应还日期 2027-01-16；
 * 借完后她手上有 3 本没还，再借《表格整理与报表制作》时，页面提示达到了上限。
 * 开头先把实例恢复成初始数据，再从界面上操作到要截的状态。画面上的日期与手册正文不一致时（不在 2026-12-17 运行），报错退出，不出图。
 *
 * 用法：先在 app/ 下运行 PORT=3230 node server.js，再运行 node 2-2-borrow.mjs。
 * 实例不在 3230 端口时，用环境变量 BASE_URL 指定，如 BASE_URL=http://127.0.0.1:3231。
 * 截图缺省写进成稿目录的 images/；要写到别处时，用环境变量 IMAGE_DIR 指定。
 */
import { fileURLToPath } from 'node:url';
import { annotate, capture, clearAnnotations, launch } from '../../../../../../skills/doc-figures/scripts/shot.mjs';

const BASE_URL = process.env.BASE_URL || 'http://127.0.0.1:3230';
const IMAGE_DIR = process.env.IMAGE_DIR || fileURLToPath(new URL('../../../成稿/images', import.meta.url));
/** 正文和截图里的“今天”（底稿第 6 节第 2 条）和由它算出的应还日期 */
const TODAY = '2026-12-17';
const DUE = '2027-01-16（借期 30 天）';

/**
 * 工作区里有内容的部分：从左侧导航、顶栏的边往里让开几个像素，宽 560，下沿到 bottom 的下边再留 20。
 * 整个工作区下半截是空白、宽 1260，放进文档后字太小，所以只截这一块。
 * @param {any} page Playwright 页面
 * @param {any} bottom 下沿要包住的元素
 * @returns {Promise<{ x: number, y: number, width: number, height: number }>} 裁剪矩形
 */
async function workRect(page, bottom) {
  const main = await page.locator('main').boundingBox();
  const last = await bottom.boundingBox();
  const top = main.y + 4;
  return { x: main.x + 2, y: top, width: 560, height: last.y + last.height + 20 - top };
}

/**
 * 核对“借书登记”页上的一行，与预期不同时报错。
 * @param {any} page Playwright 页面
 * @param {string} name 行名
 * @param {string} expected 预期的值
 */
async function expectInfo(page, name, expected) {
  const value = (await page.locator('table.info tr', { hasText: name }).locator('td').innerText()).trim();
  if (value !== expected) throw new Error(`“借书登记”页的“${name}”是“${value}”，手册正文写的是“${expected}”`);
}

const reset = await fetch(`${BASE_URL}/reset`, { method: 'POST' });
if (!reset.ok) throw new Error(`恢复初始数据失败：${reset.status}`);

const { browser, page } = await launch();
try {
  // 登录：刘晓婷（成员）
  await page.goto(`${BASE_URL}/login`);
  await page.locator('select').selectOption({ label: '刘晓婷' });
  await page.getByRole('button', { name: '登录' }).click();
  await page.waitForSelector('text=刘晓婷（成员）');

  // 图 201：在“找书”里单击《写给新人的需求笔记》的“借书”，进入“借书登记”页
  await page.locator('nav').getByRole('link', { name: '找书' }).click();
  await page.locator('tr', { hasText: '写给新人的需求笔记' }).getByRole('link', { name: '借书' }).click();
  await page.waitForSelector('h1:text-is("借书登记")');
  await page.waitForTimeout(800);
  await expectInfo(page, '书名', '写给新人的需求笔记');
  await expectInfo(page, '借出日期', TODAY);
  await expectInfo(page, '应还日期', DUE);
  const confirm = page.getByRole('button', { name: '确认借书' });
  await annotate(page, {
    boxes: [
      { target: page.locator('table.info'), label: '2', label_side: 'left' },
      { target: confirm, label: '3', label_side: 'left' },
    ],
  });
  await capture(page, `${IMAGE_DIR}/2-2-borrow-confirm.png`, { clip: await workRect(page, page.locator('.actions')), padding: 0 });
  await clearAnnotations(page);

  // 确认借书：转到“借阅记录”，核对顶部的提示
  await confirm.click();
  await page.waitForSelector('h1:text-is("借阅记录")');
  const done = (await page.locator('.flash').innerText()).trim();
  if (done !== '已登记借出《写给新人的需求笔记》，请在 2027-01-16 前归还。') throw new Error(`借书后的提示是“${done}”`);

  // 图 202：手上已有 3 本未还，再借《表格整理与报表制作》
  await page.locator('nav').getByRole('link', { name: '找书' }).click();
  await page.locator('tr', { hasText: '表格整理与报表制作' }).getByRole('link', { name: '借书' }).click();
  await page.waitForSelector('h1:text-is("借书登记")');
  await page.waitForTimeout(800);
  const prompt = page.getByText('达到了每人同时借阅的上限');
  const prompt_text = (await prompt.innerText()).trim();
  if (prompt_text !== '您手上已有 3 本书未还，达到了每人同时借阅的上限（3 本），请先还书再借。') throw new Error(`达到上限时的提示是“${prompt_text}”`);
  if (await page.getByRole('button', { name: '确认借书' }).count()) throw new Error('达到上限时页面上还有“确认借书”');
  await expectInfo(page, '书名', '表格整理与报表制作');
  // 提示条横贯整个工作区，比裁剪区宽：只圈提示的文字
  const prompt_rect = await prompt.evaluate((el) => {
    const range = document.createRange();
    range.selectNodeContents(el);
    const r = range.getBoundingClientRect();
    return { x: r.x, y: r.y, width: r.width, height: r.height };
  });
  await annotate(page, { boxes: [{ target: prompt_rect, padding: 6 }] });
  await capture(page, `${IMAGE_DIR}/2-2-borrow-limit.png`, { clip: await workRect(page, page.locator('.actions')), padding: 0 });
  await clearAnnotations(page);
} finally {
  await browser.close();
}
console.log(`已生成 ${IMAGE_DIR}/2-2-borrow-confirm.png、2-2-borrow-limit.png`);
