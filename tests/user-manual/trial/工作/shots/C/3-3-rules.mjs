#!/usr/bin/env node
/**
 * 3.3 借阅规则的截图：图 303 借阅规则页。
 *
 * 演示情形照底稿第 6 节第 2、3 条：借期 30 天、每人同时借阅的上限 3 本，不改值。
 * 开头先把实例恢复成初始数据，重放第 2 章的借、还、续借和 3.1 节的新增、修改（底稿第 6 节第 5 条），
 * 再进入“借阅规则”页截图。截完单击“保存”，核对正文里写的顶部提示。
 *
 * 用法：先在 app/ 下运行 PORT=3240 node server.js，再运行 node 3-3-rules.mjs。
 * 实例不在 3240 端口时，用环境变量 BASE_URL 指定，如 BASE_URL=http://127.0.0.1:3241。
 */
import { annotate, capture, clearAnnotations, launch } from '../../../../../../skills/doc-figures/scripts/shot.mjs';
import {
  EDIT_BOOK, IMAGE_DIR, NEW_BOOK, blurInput, fieldsRect, login, openAndFillEditBook, openAndFillNewBook, openNav, replayChapter2, resetData,
  saveBook, workRect,
} from './story.mjs';

/** “借阅规则”页的提示，正文只说它的意思 */
const HINT = '修改后只对之后的借书登记生效，已经借出的书应还日期不变。';

/**
 * 核对“借阅规则”页上两项的值。
 * @param {any} page Playwright 页面
 */
async function expectRules(page) {
  const days = await page.locator('input[name=days]').inputValue();
  const limit = await page.locator('input[name=limit]').inputValue();
  if (days !== '30' || limit !== '3') throw new Error(`借期是“${days}”，上限是“${limit}”，正文写的是 30 天、3 本`);
}

await resetData();
const { browser, page } = await launch();
try {
  await replayChapter2(page);
  await login(page, '郑佳怡', '管理员');
  // 重放 3.1 节：新增《把报告写短》，改《网页设计的基本功》的存放位置
  await openAndFillNewBook(page);
  await saveBook(page, `已新增《${NEW_BOOK.title}》。`);
  await openAndFillEditBook(page);
  await saveBook(page, `已保存《${EDIT_BOOK.title}》的修改。`);

  // 图 303：借阅规则页，借期 30 天、上限 3 本
  await openNav(page, '借阅规则');
  await expectRules(page);
  const hint = (await page.locator('main p.hint').innerText()).trim();
  if (hint !== HINT) throw new Error(`“借阅规则”页的提示是“${hint}”`);
  const save = page.getByRole('button', { name: '保存' });
  await blurInput(page);
  await page.waitForTimeout(800);
  await annotate(page, {
    boxes: [
      { target: await fieldsRect(page), label: '2', label_side: 'left' },
      { target: save, label: '3', label_side: 'left' },
    ],
  });
  await capture(page, `${IMAGE_DIR}/3-3-rules.png`, { clip: await workRect(page, save), padding: 0 });
  await clearAnnotations(page);

  // 单击“保存”：留在“借阅规则”页，顶部提示已保存，值不变
  await save.click();
  await page.waitForSelector('main .flash');
  const done = (await page.locator('.flash').innerText()).trim();
  if (done !== '借阅规则已保存。') throw new Error(`保存后的提示是“${done}”`);
  await expectRules(page);
} finally {
  await browser.close();
}
console.log(`已生成 ${IMAGE_DIR}/3-3-rules.png`);
