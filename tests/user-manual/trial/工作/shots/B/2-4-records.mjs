#!/usr/bin/env node
/**
 * 2.4 借阅记录的截图：图 205 筛选与导出（管理员）、图 206 续借（成员）。
 *
 * 演示情形：恢复初始数据后先重放 2.2（刘晓婷借《写给新人的需求笔记》）、2.3（刘晓婷还《跑步入门十二周》）。
 * 图 205：管理员郑佳怡在“借阅记录”里把“是否归还”选为“未归还”并查询，列表里有孙雨桐已逾期 8 天的《海边的灯塔看守人》；
 * 再单击“导出”，核对下载的表格文件的列。
 * 图 206：刘晓婷在“借阅记录”里续借《阳台上的小菜园》；续借后核对提示和应还日期（2027-01-07 改为 2027-02-06）。
 * 画面与手册正文对不上时（如不在 2026-12-17 运行）报错退出，不出图。
 *
 * 用法：先在 app/ 下运行 PORT=3230 node server.js，再运行 node 2-4-records.mjs。
 */
import fs from 'node:fs';
import { annotate, capture, clearAnnotations, launch } from '../../../../../../skills/doc-figures/scripts/shot.mjs';
import { IMAGE_DIR, expect, flashText, login, openNav, replayBorrow, replayReturn, resetData, workRect } from './story.mjs';

/**
 * 列表里含某个书名的一行的各格文字。
 * @param {any} page Playwright 页面
 * @param {string} title 书名
 * @returns {Promise<string[]>} 各格文字
 */
async function rowCells(page, title) {
  return (await page.locator('main tbody tr', { hasText: title }).locator('td').allInnerTexts()).map((t) => t.trim());
}

await resetData();
// 两张都是列表页，视口宽 1100（底稿第 7 节第 4 条）：表格不折行，放进文档后字比 1440 宽时大
const { browser, page } = await launch({ width: 1100 });
try {
  await login(page, '刘晓婷');
  await replayBorrow(page);
  await replayReturn(page);

  // 图 205：管理员把“是否归还”选为“未归还”，单击“查询”
  await login(page, '郑佳怡');
  await openNav(page, '借阅记录');
  const toolbar = page.locator('main form.toolbar');
  await toolbar.locator('select').nth(1).selectOption({ label: '未归还' });
  const query = page.getByRole('button', { name: '查询' });
  await query.click();
  await page.waitForSelector('h1:text-is("借阅记录")');
  await page.waitForTimeout(800);
  const rows = page.locator('main tbody tr');
  expect((await rows.count()) === 8, `筛选“未归还”后列出 ${await rows.count()} 条记录`);
  const late = await rowCells(page, '海边的灯塔看守人');
  expect(late[1] === '孙雨桐' && late[5] === '已逾期 8 天', `《海边的灯塔看守人》这一行是“${late.join('｜')}”`);
  const exporter = page.getByRole('link', { name: '导出' });
  await annotate(page, {
    boxes: [
      { target: [toolbar.locator('label').first(), toolbar.locator('select').nth(1)], label: '2', label_side: 'left' },
      { target: query, label: '3' },
      { target: exporter, label: '4' },
      { target: page.locator('main tbody tr', { hasText: '海边的灯塔看守人' }) },
    ],
  });
  const table = page.locator('main table');
  await capture(page, `${IMAGE_DIR}/2-4-filter-export.png`, { clip: await workRect(page, { bottom: table, right: table }), padding: 0 });
  await clearAnnotations(page);

  // 单击“导出”：下载的表格文件按列表里当前列出的记录写，核对列名和行数
  const [download] = await Promise.all([page.waitForEvent('download'), exporter.click()]);
  const csv = fs.readFileSync(await download.path(), 'utf8').replace(/^﻿/, '').trim().split(/\r?\n/);
  expect(csv[0] === '书名,作者,借阅人,借出日期,应还日期,归还日期,状态', `导出的表格文件的列是“${csv[0]}”`);
  expect(csv.length === 9, `导出的表格文件有 ${csv.length - 1} 条记录，列表里是 8 条`);

  // 图 206：刘晓婷在“借阅记录”里续借《阳台上的小菜园》
  await login(page, '刘晓婷');
  await openNav(page, '借阅记录');
  await page.waitForTimeout(800);
  const before = await rowCells(page, '阳台上的小菜园');
  expect(before[2] === '2027-01-07' && before[4] === '借阅中', `续借前《阳台上的小菜园》这一行是“${before.join('｜')}”`);
  const renew = page.locator('main tbody tr', { hasText: '阳台上的小菜园' }).getByRole('button', { name: '续借' });
  // “续借”紧挨着左边的“还书”，框只留 2 像素，免得压到“还书”
  await annotate(page, { boxes: [{ target: renew, label: '2', label_side: 'right', padding: 2 }] });
  await capture(page, `${IMAGE_DIR}/2-4-renew.png`, { clip: await workRect(page, { bottom: table, right: table }), padding: 0 });
  await clearAnnotations(page);

  await renew.click();
  await page.waitForSelector('h1:text-is("借阅记录")');
  const done = await flashText(page);
  expect(done === '已续借《阳台上的小菜园》，应还日期改为 2027-02-06。', `续借后的提示是“${done}”`);
  const after = await rowCells(page, '阳台上的小菜园');
  expect(after[2] === '2027-02-06（已续借）', `续借后的应还日期是“${after[2]}”`);
  const left = await page.locator('main tbody tr', { hasText: '阳台上的小菜园' }).getByRole('button', { name: '续借' }).count();
  expect(left === 0, '续借后这一行还有“续借”');
} finally {
  await browser.close();
}
console.log(`已生成 ${IMAGE_DIR}/2-4-filter-export.png、2-4-renew.png`);
