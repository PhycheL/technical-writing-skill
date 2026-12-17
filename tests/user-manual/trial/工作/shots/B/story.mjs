/**
 * 第 2 章截图脚本（2.1、2.3、2.4）共用的几步：恢复初始数据、登录、裁剪工作区、重放故事线上前面各节的操作。
 *
 * 故事线照底稿第 6 节第 5 条：从初始数据起，依次是 2.2 刘晓婷借《写给新人的需求笔记》、2.3 刘晓婷还《跑步入门十二周》、
 * 2.4 刘晓婷续借《阳台上的小菜园》。每个脚本恢复初始数据后，先重放本节之前的几步，再操作、截本节。
 * 裁剪照 2.2 节的截图脚本 2-2-borrow.mjs 里的 workRect（底稿第 7 节第 4 条），这里多了“宽取到某个元素右边”的写法，给列表页用。
 *
 * 实例不在 3230 端口时，用环境变量 BASE_URL 指定，如 BASE_URL=http://127.0.0.1:3231。
 * 截图缺省写进成稿目录的 images/；要写到别处时，用环境变量 IMAGE_DIR 指定。
 */

import { fileURLToPath } from 'node:url';
export const BASE_URL = process.env.BASE_URL || 'http://127.0.0.1:3230';
export const IMAGE_DIR = process.env.IMAGE_DIR || fileURLToPath(new URL('../../../成稿/images', import.meta.url));

/**
 * 条件不成立时报错：画面与手册正文对不上时不出图。
 * @param {boolean} ok 条件
 * @param {string} message 对不上的是什么
 */
export function expect(ok, message) {
  if (!ok) throw new Error(message);
}

/** 把实例恢复成初始数据（app/README.md“恢复数据”）。 */
export async function resetData() {
  const response = await fetch(`${BASE_URL}/reset`, { method: 'POST' });
  expect(response.ok, `恢复初始数据失败：${response.status}`);
}

/**
 * 在登录页选账号登录；已登录时先单击顶栏的“退出”。
 * @param {any} page Playwright 页面
 * @param {string} name 账号（同事的姓名）
 */
export async function login(page, name) {
  if (!page.url().startsWith(BASE_URL)) await page.goto(`${BASE_URL}/login`);
  const logout = page.getByRole('link', { name: '退出' });
  if (await logout.count()) await logout.click();
  await page.locator('select').selectOption({ label: name });
  await page.getByRole('button', { name: '登录' }).click();
  await page.waitForSelector('header .who');
  const who = (await page.locator('header .who').innerText()).trim();
  expect(who.startsWith(name), `登录后顶栏是“${who}”，不是 ${name}`);
}

/**
 * 单击左侧导航的一项，等页面标题出来。
 * @param {any} page Playwright 页面
 * @param {string} name 导航项，也是页面标题
 */
export async function openNav(page, name) {
  await page.locator('nav').getByRole('link', { name }).click();
  await page.waitForSelector(`h1:text-is("${name}")`);
}

/**
 * 工作区里有内容的部分：左上角从工作区的左上角往里让开 2、4 像素（避开左侧导航、顶栏的边），
 * 宽取到 right 的右边再留 20（不给 right 时宽 560，表单页用），下沿到 bottom 的下边再留 20。
 * @param {any} page Playwright 页面
 * @param {{ bottom: any, right?: any }} edge 下沿、右沿要包住的元素
 * @returns {Promise<{ x: number, y: number, width: number, height: number }>} 裁剪矩形，capture 时给 padding: 0
 */
export async function workRect(page, { bottom, right }) {
  const main = await page.locator('main').boundingBox();
  const last = await bottom.boundingBox();
  const x = main.x + 2;
  const y = main.y + 4;
  let width = 560;
  if (right) {
    const box = await right.boundingBox();
    width = box.x + box.width + 20 - x;
  }
  return { x, y, width, height: last.y + last.height + 20 - y };
}

/**
 * 页面顶部提示条的文字。
 * @param {any} page Playwright 页面
 * @returns {Promise<string>} 提示
 */
export async function flashText(page) {
  return (await page.locator('main .flash').innerText()).trim();
}

/**
 * 重放 2.2：刘晓婷在“找书”里借《写给新人的需求笔记》。调用前已用刘晓婷登录。
 * @param {any} page Playwright 页面
 */
export async function replayBorrow(page) {
  await openNav(page, '找书');
  await page.locator('tr', { hasText: '写给新人的需求笔记' }).getByRole('link', { name: '借书' }).click();
  await page.waitForSelector('h1:text-is("借书登记")');
  await page.getByRole('button', { name: '确认借书' }).click();
  await page.waitForSelector('h1:text-is("借阅记录")');
  expect((await flashText(page)) === '已登记借出《写给新人的需求笔记》，请在 2027-01-16 前归还。', '重放 2.2 的借书没有成功');
}

/**
 * 重放 2.3：刘晓婷在“借阅记录”里还《跑步入门十二周》。调用前已用刘晓婷登录。
 * @param {any} page Playwright 页面
 */
export async function replayReturn(page) {
  await openNav(page, '借阅记录');
  await page.locator('tr', { hasText: '跑步入门十二周' }).getByRole('link', { name: '还书' }).click();
  await page.waitForSelector('h1:text-is("还书登记")');
  await page.getByRole('button', { name: '确认还书' }).click();
  await page.waitForSelector('h1:text-is("借阅记录")');
  expect((await flashText(page)) === '已登记归还《跑步入门十二周》，谢谢！', '重放 2.3 的还书没有成功');
}
