#!/usr/bin/env node
/**
 * 3.1 图书管理的截图：图 301 新增图书页、图 302 修改图书页。
 *
 * 演示情形照底稿第 6 节第 3 条：郑佳怡新增《把报告写短》，作者“何以安”，类别“业务”，存放位置“1 号架 2 层”；
 * 修改时把《网页设计的基本功》的存放位置改为“1 号架 3 层”。
 * 开头先把实例恢复成初始数据，重放第 2 章的借、还、续借（底稿第 6 节第 5 条），再从界面上操作到要截的状态。
 * 截完每张图后单击“保存”，核对正文里写的结果：页面转到“图书管理”、顶部的提示、“找书”里的显示。
 *
 * 用法：先在 app/ 下运行 PORT=3240 node server.js，再运行 node 3-1-books.mjs。
 * 实例不在 3240 端口时，用环境变量 BASE_URL 指定，如 BASE_URL=http://127.0.0.1:3241。
 */
import { annotate, capture, clearAnnotations, launch } from '../../../../../../skills/doc-figures/scripts/shot.mjs';
import {
  EDIT_BOOK, IMAGE_DIR, NEW_BOOK, blurInput, fieldsRect, login, openAndFillEditBook, openAndFillNewBook, openNav, replayChapter2, resetData,
  saveBook, workRect,
} from './story.mjs';

/**
 * 标注表单页：第 2 步圈住四项（名称和输入框），第 3 步圈住“保存”，再裁剪截图。
 * @param {any} page Playwright 页面
 * @param {string} out_path 输出 PNG 的绝对路径
 */
async function shootForm(page, out_path) {
  await blurInput(page);
  await page.waitForTimeout(800);
  await annotate(page, {
    boxes: [
      { target: await fieldsRect(page), label: '2', label_side: 'left' },
      { target: page.getByRole('button', { name: '保存' }), label: '3', label_side: 'left' },
    ],
  });
  await capture(page, out_path, { clip: await workRect(page, page.locator('.actions')), padding: 0 });
  await clearAnnotations(page);
}

await resetData();
const { browser, page } = await launch();
try {
  await replayChapter2(page);
  await login(page, '郑佳怡', '管理员');

  // 图 301：新增《把报告写短》
  await openAndFillNewBook(page);
  await shootForm(page, `${IMAGE_DIR}/3-1-add-book.png`);
  await saveBook(page, `已新增《${NEW_BOOK.title}》。`);
  const count = (await page.locator('.toolbar .hint').innerText()).trim();
  if (count !== '共 21 本') throw new Error(`新增后图书总数是“${count}”`);
  const last_row = (await page.locator('tbody tr').last().innerText()).replace(/\s+/g, ' ').trim();
  if (last_row !== `${NEW_BOOK.title} ${NEW_BOOK.author} ${NEW_BOOK.category} ${NEW_BOOK.place} 在架 修改`) throw new Error(`列表最后一行是“${last_row}”`);

  // 图 302：修改《网页设计的基本功》的存放位置
  await openAndFillEditBook(page);
  await shootForm(page, `${IMAGE_DIR}/3-1-edit-book.png`);
  await saveBook(page, `已保存《${EDIT_BOOK.title}》的修改。`);

  // 结果：“找书”里新书在架、可以借，改过的书显示新的存放位置
  await openNav(page, '找书');
  const new_row = page.locator('tr', { hasText: NEW_BOOK.title });
  if ((await new_row.locator('td').nth(4).innerText()).trim() !== '在架') throw new Error('“找书”里新书的状态不是“在架”');
  if (!(await new_row.getByRole('link', { name: '借书' }).count())) throw new Error('“找书”里新书没有“借书”');
  const place = (await page.locator('tr', { hasText: EDIT_BOOK.title }).locator('td').nth(3).innerText()).trim();
  if (place !== EDIT_BOOK.place) throw new Error(`“找书”里《${EDIT_BOOK.title}》的存放位置是“${place}”`);
} finally {
  await browser.close();
}
console.log(`已生成 ${IMAGE_DIR}/3-1-add-book.png、3-1-edit-book.png`);
