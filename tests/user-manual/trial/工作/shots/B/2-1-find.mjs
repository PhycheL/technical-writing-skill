#!/usr/bin/env node
/**
 * 2.1 图书查询的截图：图 203 找书页。
 *
 * 演示情形：刘晓婷在“找书”里按类别筛选“业务”，列出 5 本书，其中《数据分析的第一堂课》已借出（王浩然，2026-12-28 应还），
 * 其余在架，包括她在 2.2 节借的《写给新人的需求笔记》。2.1 在故事线的借书之前，恢复初始数据后不用重放。
 * 画面与手册正文对不上时（如不在 2026-12-17 运行）报错退出，不出图。
 *
 * 用法：先在 app/ 下运行 PORT=3230 node server.js，再运行 node 2-1-find.mjs。
 */
import { annotate, capture, clearAnnotations, launch } from '../../../../../../skills/doc-figures/scripts/shot.mjs';
import { IMAGE_DIR, expect, login, openNav, resetData, workRect } from './story.mjs';

await resetData();
// 列表页视口宽 1100（底稿第 7 节第 4 条）：表格不折行，放进文档后字比 1440 宽时大
const { browser, page } = await launch({ width: 1100 });
try {
  await login(page, '刘晓婷');
  await openNav(page, '找书');
  await page.locator('main select').selectOption({ label: '业务' });
  const query = page.getByRole('button', { name: '查询' });
  await query.click();
  await page.waitForSelector('h1:text-is("找书")');
  await page.waitForTimeout(800);

  const rows = page.locator('main tbody tr');
  expect((await rows.count()) === 5, `按“业务”筛选后列出 ${await rows.count()} 本书，正文按 5 本写`);
  const lent = (await page.locator('tr', { hasText: '数据分析的第一堂课' }).locator('td').nth(4).innerText()).trim();
  expect(lent === '已借出（王浩然，2026-12-28 应还）', `《数据分析的第一堂课》的状态是“${lent}”`);

  const status_column = [page.locator('main thead th', { hasText: '状态' }), rows.last().locator('td').nth(4)];
  await annotate(page, {
    boxes: [
      { target: [page.locator('main form.toolbar input'), page.locator('main form.toolbar select')], label: '2', label_side: 'left' },
      { target: query, label: '3', label_side: 'right' },
      { target: status_column },
    ],
  });
  const table = page.locator('main table');
  await capture(page, `${IMAGE_DIR}/2-1-find-books.png`, { clip: await workRect(page, { bottom: table, right: table }), padding: 0 });
  await clearAnnotations(page);
} finally {
  await browser.close();
}
console.log(`已生成 ${IMAGE_DIR}/2-1-find-books.png`);
