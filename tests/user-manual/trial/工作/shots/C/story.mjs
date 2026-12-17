/**
 * 第 3 章截图脚本共用的几步：恢复初始数据、登录退出、重放第 2 章的借还操作、图书管理的新增和修改、裁剪矩形。
 *
 * 全书一条故事线（底稿第 6 节第 3、5 条）：从初始数据起，刘晓婷依次借《写给新人的需求笔记》、
 * 还《跑步入门十二周》、续借《阳台上的小菜园》；之后管理员郑佳怡新增《把报告写短》、
 * 把《网页设计的基本功》的存放位置改为“1 号架 3 层”；借阅规则不改值。
 * 每一步都在界面上操作，操作后核对页面顶部的提示，与预期不同时报错退出。
 *
 * 实例缺省在 3240 端口；不在时用环境变量 BASE_URL 指定，如 BASE_URL=http://127.0.0.1:3241。
 * 截图缺省写进成稿目录的 images/；要写到别处时，用环境变量 IMAGE_DIR 指定。
 */

import { fileURLToPath } from 'node:url';
export const BASE_URL = process.env.BASE_URL || 'http://127.0.0.1:3240';
export const IMAGE_DIR = process.env.IMAGE_DIR || fileURLToPath(new URL('../../../成稿/images', import.meta.url));

/** 3.1 节新增的书（底稿第 6 节第 3 条） */
export const NEW_BOOK = { title: '把报告写短', author: '何以安', category: '业务', place: '1 号架 2 层' };
/** 3.1 节修改的书：原来在“1 号架 2 层”，改到“1 号架 3 层” */
export const EDIT_BOOK = { title: '网页设计的基本功', author: '苏小满', category: '业务', place_before: '1 号架 2 层', place: '1 号架 3 层' };

/** 把实例恢复成初始数据。 */
export async function resetData() {
  const reset = await fetch(`${BASE_URL}/reset`, { method: 'POST' });
  if (!reset.ok) throw new Error(`恢复初始数据失败：${reset.status}`);
}

/**
 * 在登录页选账号登录。
 * @param {any} page Playwright 页面
 * @param {string} name 账号（姓名）
 * @param {string} role 角色，顶栏显示为“姓名（角色）”
 */
export async function login(page, name, role) {
  await page.goto(`${BASE_URL}/login`);
  await page.locator('select').selectOption({ label: name });
  await page.getByRole('button', { name: '登录' }).click();
  await page.waitForSelector(`text=${name}（${role}）`);
}

/**
 * 单击顶栏的“退出”，回到登录页。
 * @param {any} page Playwright 页面
 */
export async function logout(page) {
  await page.locator('header').getByRole('link', { name: '退出' }).click();
  await page.waitForSelector('button:text-is("登录")');
}

/**
 * 单击左侧导航的一项，等页面标题出现。
 * @param {any} page Playwright 页面
 * @param {string} name 导航项，也是页面标题
 */
export async function openNav(page, name) {
  await page.locator('nav').getByRole('link', { name }).click();
  await page.waitForSelector(`h1:text-is("${name}")`);
}

/**
 * 核对页面顶部的提示以 prefix 开头。提示里有随运行日期变的应还日期时，只核对前半句。
 * @param {any} page Playwright 页面
 * @param {string} prefix 提示的开头
 */
export async function expectFlash(page, prefix) {
  const text = (await page.locator('.flash').innerText()).trim();
  if (!text.startsWith(prefix)) throw new Error(`页面顶部的提示是“${text}”，预期以“${prefix}”开头`);
}

/**
 * 重放第 2 章的三步操作（底稿第 6 节第 5 条）：刘晓婷借、还、续借，做完退出。
 * @param {any} page Playwright 页面
 */
export async function replayChapter2(page) {
  await login(page, '刘晓婷', '成员');
  // 2.2 借《写给新人的需求笔记》
  await openNav(page, '找书');
  await page.locator('tr', { hasText: '写给新人的需求笔记' }).getByRole('link', { name: '借书' }).click();
  await page.waitForSelector('h1:text-is("借书登记")');
  await page.getByRole('button', { name: '确认借书' }).click();
  await page.waitForSelector('h1:text-is("借阅记录")');
  await expectFlash(page, '已登记借出《写给新人的需求笔记》');
  // 2.3 还《跑步入门十二周》
  await page.locator('tr', { hasText: '跑步入门十二周' }).getByRole('link', { name: '还书' }).click();
  await page.waitForSelector('h1:text-is("还书登记")');
  await page.getByRole('button', { name: '确认还书' }).click();
  await page.waitForSelector('h1:text-is("借阅记录")');
  await expectFlash(page, '已登记归还《跑步入门十二周》');
  // 2.4 续借《阳台上的小菜园》
  await page.locator('tr', { hasText: '阳台上的小菜园' }).getByRole('button', { name: '续借' }).click();
  await page.waitForSelector('h1:text-is("借阅记录")');
  await expectFlash(page, '已续借《阳台上的小菜园》');
  await logout(page);
}

/**
 * 从“图书管理”页单击“新增图书”，进入“新增图书”页，依次填好各项。
 * @param {any} page Playwright 页面
 */
export async function openAndFillNewBook(page) {
  await openNav(page, '图书管理');
  await page.getByRole('link', { name: '新增图书' }).click();
  await page.waitForSelector('h1:text-is("新增图书")');
  await page.locator('input[name=title]').fill(NEW_BOOK.title);
  await page.locator('input[name=author]').fill(NEW_BOOK.author);
  await page.locator('select[name=category]').selectOption({ label: NEW_BOOK.category });
  await page.locator('input[name=place]').fill(NEW_BOOK.place);
}

/**
 * 从“图书管理”列表单击要修改的书的“修改”，进入“修改图书”页，核对带出的原值，再改存放位置。
 * @param {any} page Playwright 页面
 */
export async function openAndFillEditBook(page) {
  await openNav(page, '图书管理');
  await page.locator('tr', { hasText: EDIT_BOOK.title }).getByRole('link', { name: '修改' }).click();
  await page.waitForSelector('h1:text-is("修改图书")');
  const before = {
    title: await page.locator('input[name=title]').inputValue(),
    author: await page.locator('input[name=author]').inputValue(),
    category: await page.locator('select[name=category]').inputValue(),
    place: await page.locator('input[name=place]').inputValue(),
  };
  const expected = { title: EDIT_BOOK.title, author: EDIT_BOOK.author, category: EDIT_BOOK.category, place: EDIT_BOOK.place_before };
  if (JSON.stringify(before) !== JSON.stringify(expected)) throw new Error(`“修改图书”页带出的原值是 ${JSON.stringify(before)}`);
  await page.locator('input[name=place]').fill(EDIT_BOOK.place);
}

/**
 * 在“新增图书”或“修改图书”页单击“保存”，核对转到“图书管理”和顶部的提示。
 * @param {any} page Playwright 页面
 * @param {string} flash 预期的提示，整句
 */
export async function saveBook(page, flash) {
  await page.getByRole('button', { name: '保存' }).click();
  await page.waitForSelector('h1:text-is("图书管理")');
  const text = (await page.locator('.flash').innerText()).trim();
  if (text !== flash) throw new Error(`保存后的提示是“${text}”，预期是“${flash}”`);
}

/**
 * 表单里各项占的区域：各项名称的文字和输入框、下拉框的外接矩形。
 * 各项的名称是占满整行的块，直接圈它会圈到工作区的右边，所以名称只量文字本身。
 * @param {any} page Playwright 页面
 * @returns {Promise<{ x: number, y: number, width: number, height: number }>} 视口坐标矩形
 */
export async function fieldsRect(page) {
  return page.locator('main form').evaluate((form) => {
    const rect_list = [];
    for (const field of form.querySelectorAll('.field')) {
      const range = document.createRange();
      range.selectNodeContents(field.querySelector('label'));
      rect_list.push(range.getBoundingClientRect());
      rect_list.push(field.querySelector('input, select').getBoundingClientRect());
    }
    const left = Math.min(...rect_list.map((r) => r.left));
    const top = Math.min(...rect_list.map((r) => r.top));
    const right = Math.max(...rect_list.map((r) => r.right));
    const bottom = Math.max(...rect_list.map((r) => r.bottom));
    return { x: left, y: top, width: right - left, height: bottom - top };
  });
}

/**
 * 去掉输入框的焦点：刚输入完的框带着蓝色的焦点框，截图前去掉，画面上只有红框标注。
 * @param {any} page Playwright 页面
 */
export async function blurInput(page) {
  await page.evaluate(() => document.activeElement?.blur());
}

/**
 * 工作区里有内容的部分（底稿第 7 节第 4 条，照 shots/B/2-2-borrow.mjs 的 workRect）：
 * 从左侧导航、顶栏的边往里让开几个像素，宽 560，下沿到 bottom 的下边再留 20。
 * @param {any} page Playwright 页面
 * @param {any} bottom 下沿要包住的元素
 * @returns {Promise<{ x: number, y: number, width: number, height: number }>} 裁剪矩形
 */
export async function workRect(page, bottom) {
  const main = await page.locator('main').boundingBox();
  const last = await bottom.boundingBox();
  const top = main.y + 4;
  return { x: main.x + 2, y: top, width: 560, height: last.y + last.height + 20 - top };
}
