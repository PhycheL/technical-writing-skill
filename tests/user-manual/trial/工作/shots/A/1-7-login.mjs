#!/usr/bin/env node
/**
 * 1.7 登录与授权的截图：图 101 登录页。
 *
 * 演示情形照底稿第 6 节第 3 条：登录页选“郑佳怡”。第 1 章在借还各节之前，恢复初始数据后不用重放别的操作（底稿第 6 节第 5 条）。
 * 只截登录框（底稿第 7 节第 4 条）；红框标出步骤 1 的“账号”下拉框、步骤 2 的“登录”，与 1.7 节“操作步骤”的序号一致。
 * 画面与手册正文不一致时（选中的不是管理员一组的“郑佳怡”、按钮名不对），报错退出，不出图。
 *
 * 用法：先在 app/ 下运行 PORT=3220 node server.js，再运行 node 1-7-login.mjs。
 * 实例不在 3220 端口时，用环境变量 BASE_URL 指定，如 BASE_URL=http://127.0.0.1:3221。
 * 截图缺省写进成稿目录的 images/；要写到别处时，用环境变量 IMAGE_DIR 指定。
 */
import { fileURLToPath } from 'node:url';
import { annotate, capture, clearAnnotations, launch } from '../../../../../../skills/doc-figures/scripts/shot.mjs';

const BASE_URL = process.env.BASE_URL || 'http://127.0.0.1:3220';
const IMAGE_DIR = process.env.IMAGE_DIR || fileURLToPath(new URL('../../../成稿/images', import.meta.url));
const OUT = `${IMAGE_DIR}/1-7-login.png`;

const reset = await fetch(`${BASE_URL}/reset`, { method: 'POST' });
if (!reset.ok) throw new Error(`恢复初始数据失败：${reset.status}`);

const { browser, page } = await launch();
try {
  await page.goto(`${BASE_URL}/login`);
  await page.waitForSelector('form.login');
  const label = (await page.locator('form.login .field label').innerText()).trim();
  if (label !== '账号') throw new Error(`登录页下拉框的名称是“${label}”，手册正文写的是“账号”`);

  // 步骤 1：在“账号”下拉框里选择自己的姓名（演示用管理员郑佳怡）
  const account = page.locator('form.login select');
  await account.selectOption({ label: '郑佳怡' });
  const [chosen, group] = await account.evaluate((el) => {
    const option = el.options[el.selectedIndex];
    return [option.text, option.parentElement.label || ''];
  });
  if (chosen !== '郑佳怡' || group !== '管理员') throw new Error(`下拉框里选中的是“${group}”一组的“${chosen}”`);
  // 选好后让下拉框失去焦点，画面上不留焦点框
  await account.evaluate((el) => el.blur());

  // 步骤 2：单击“登录”
  const login = page.getByRole('button', { name: '登录' });
  if ((await login.count()) !== 1) throw new Error('登录页上找不到“登录”按钮');
  await page.waitForTimeout(800);

  await annotate(page, {
    boxes: [
      { target: account, label: '1', label_side: 'left' },
      { target: login, label: '2', label_side: 'left' },
    ],
  });
  await capture(page, OUT, { clip: page.locator('form.login') });
  await clearAnnotations(page);
} finally {
  await browser.close();
}
console.log(`已生成 ${OUT}`);
