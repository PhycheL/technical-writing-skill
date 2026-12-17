#!/usr/bin/env node
/**
 * 2.3 还书登记的截图：图 204 还书登记页。
 *
 * 演示情形：恢复初始数据后先重放 2.2（刘晓婷借《写给新人的需求笔记》），再由刘晓婷还《跑步入门十二周》
 * （2 号架 3 层，应还日期 2026-12-31），截“还书登记”页；确认还书后核对提示和“找书”里的状态。
 * 画面与手册正文对不上时（如不在 2026-12-17 运行）报错退出，不出图。
 *
 * 用法：先在 app/ 下运行 PORT=3230 node server.js，再运行 node 2-3-return.mjs。
 */
import { annotate, capture, clearAnnotations, launch } from '../../../../../../skills/doc-figures/scripts/shot.mjs';
import { IMAGE_DIR, expect, flashText, login, openNav, replayBorrow, resetData, workRect } from './story.mjs';

/**
 * “还书登记”页上一行的值。
 * @param {any} page Playwright 页面
 * @param {string} name 行名
 * @returns {Promise<string>} 值
 */
async function info(page, name) {
  return (await page.locator('table.info tr', { hasText: name }).locator('td').innerText()).trim();
}

await resetData();
const { browser, page } = await launch();
try {
  await login(page, '刘晓婷');
  await replayBorrow(page);

  // 图 204：在“借阅记录”里单击《跑步入门十二周》的“还书”，进入“还书登记”页
  await openNav(page, '借阅记录');
  await page.locator('tr', { hasText: '跑步入门十二周' }).getByRole('link', { name: '还书' }).click();
  await page.waitForSelector('h1:text-is("还书登记")');
  await page.waitForTimeout(800);
  expect((await info(page, '书名')) === '跑步入门十二周', '“还书登记”页的书名不对');
  expect((await info(page, '存放位置')) === '2 号架 3 层', '“还书登记”页的存放位置不对');
  expect((await info(page, '应还日期')) === '2026-12-31', '“还书登记”页的应还日期不对');
  expect((await info(page, '归还日期')) === '2026-12-17', '“还书登记”页的归还日期不是 2026-12-17');
  expect((await page.locator('main .flash').count()) === 0, '“还书登记”页顶部有提示，这本书不该逾期');
  const confirm = page.getByRole('button', { name: '确认还书' });
  await annotate(page, {
    boxes: [
      { target: page.locator('table.info'), label: '2', label_side: 'left' },
      { target: confirm, label: '3', label_side: 'left' },
    ],
  });
  await capture(page, `${IMAGE_DIR}/2-3-return-confirm.png`, { clip: await workRect(page, { bottom: page.locator('.actions') }), padding: 0 });
  await clearAnnotations(page);

  // 确认还书：转到“借阅记录”，核对提示、这一行和“找书”里的状态
  await confirm.click();
  await page.waitForSelector('h1:text-is("借阅记录")');
  const done = await flashText(page);
  expect(done === '已登记归还《跑步入门十二周》，谢谢！', `还书后的提示是“${done}”`);
  const cells = await page.locator('tr', { hasText: '跑步入门十二周' }).locator('td').allInnerTexts();
  expect(cells[3].trim() === '2026-12-17' && cells[4].trim() === '已归还', `还书后这一行是“${cells.join('｜')}”`);
  await openNav(page, '找书');
  const status = (await page.locator('tr', { hasText: '跑步入门十二周' }).locator('td').nth(4).innerText()).trim();
  expect(status === '在架', `还书后“找书”里的状态是“${status}”`);
} finally {
  await browser.close();
}
console.log(`已生成 ${IMAGE_DIR}/2-3-return-confirm.png`);
