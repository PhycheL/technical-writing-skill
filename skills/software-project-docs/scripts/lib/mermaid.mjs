/**
 * 旧 Mermaid 页面的共用部分，render-mermaid.mjs、check-mermaid.mjs 用它：
 * - 载入出稿工具（doc-output）里“打开 Mermaid 页面并等渲染完”的那一份（scripts/visio/mermaid-page.mjs），不另写一份；
 * - 认出 Mermaid 页面：真正的 <pre> 起始标签，class 按空白拆开后有 mermaid，注释、脚本里写的不算（与转 Visio 的认法相同）；
 * - 读命令行里的 --allow。
 *
 * 浏览器的查找照画图技能（doc-figures）：环境变量 FIGURE_PLAYWRIGHT_DIR、FIGURE_BROWSER_CHANNEL。
 */
import { existsSync, readFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

/** 本技能的目录 */
export const SKILL_DIR = resolve(fileURLToPath(new URL('.', import.meta.url)), '../..');

/** 出稿工具里打开 Mermaid 页面的脚本：本技能旁边的 doc-output */
export const MERMAID_PAGE_SCRIPT = resolve(SKILL_DIR, '../doc-output/scripts/visio/mermaid-page.mjs');

/**
 * 载入出稿工具的 mermaid-page.mjs；找不到时说明原因，以退出码 2 结束。
 * @returns {Promise<object>} 模块：listDiagramHtml、launchDiagramPage、openDiagram、EnvironmentError
 */
export async function loadMermaidPage() {
  if (!existsSync(MERMAID_PAGE_SCRIPT)) {
    console.error(`找不到出稿工具打开 Mermaid 页面的脚本：${MERMAID_PAGE_SCRIPT}\n`
      + '本技能和出稿工具（doc-output）、画图技能（doc-figures）要并排放在同一个目录下。');
    process.exit(2);
  }
  return import(pathToFileURL(MERMAID_PAGE_SCRIPT).href);
}

/**
 * 页面是不是旧的 Mermaid 页面。
 * @param {string} html_text 页面全文
 * @returns {boolean}
 */
export function isMermaidPage(html_text) {
  const text = html_text
    .replace(/<!--[\s\S]*?-->/g, '')
    .replace(/<script\b[\s\S]*?<\/script\s*>/gi, '');
  for (const tag of text.matchAll(/<pre\b([^>]*)>/gi)) {
    const match = tag[1].match(/\bclass\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'>]+))/i);
    if (!match) continue;
    const value = match[1] ?? match[2] ?? match[3] ?? '';
    if (value.split(/\s+/).includes('mermaid')) return true;
  }
  return false;
}

/**
 * 列出目录里的 Mermaid 页面，可按文件名关键字过滤。
 * @param {object} page_module mermaid-page.mjs 模块
 * @param {string} source_dir 页面所在目录
 * @param {string} [keyword] 文件名关键字
 * @returns {{ pages: string[], others: string[] }} Mermaid 页面和别的 .html 页面的文件名
 */
export function listMermaidPages(page_module, source_dir, keyword) {
  const pages = [];
  const others = [];
  for (const name of page_module.listDiagramHtml(source_dir, keyword)) {
    const text = readFileSync(join(source_dir, name), 'utf8');
    (isMermaidPage(text) ? pages : others).push(name);
  }
  return { pages, others };
}

/** Mermaid 页面引用的三个文件，放在页面旁边的 assets/ 里 */
export const PAGE_ASSETS = ['mermaid.min.js', 'diagram.js', 'diagram.css'];

/**
 * 页面目录的 assets/ 里缺了哪几个文件。
 * @param {string} source_dir 页面所在目录
 * @returns {string[]} 缺的文件名
 */
export function missingAssets(source_dir) {
  return PAGE_ASSETS.filter((name) => !existsSync(join(source_dir, 'assets', name)));
}

/**
 * 缺了页面要的文件时说明怎样补，以退出码 2 结束。
 * @param {string} source_dir 页面所在目录
 */
export function requireAssets(source_dir) {
  const missing = missingAssets(source_dir);
  if (missing.length === 0) return;
  console.error(`${join(source_dir, 'assets')} 里缺 ${missing.join('、')}。Mermaid 页面要这三个文件：`
    + 'diagram.js、diagram.css 从本技能的 assets/mermaid/ 复制；mermaid.min.js 用 12.3.0 版，'
    + '见本技能 references/mermaid.md 的“页面要的文件”。');
  process.exit(2);
}

/**
 * 从参数里取出所有 --allow 词,词（可给几次）。
 * @param {string[]} argument_list 命令行参数，取出的部分从中删去
 * @returns {string[] | null} 追加的词；--allow 后面没有值时返回 null
 */
export function takeAllowWords(argument_list) {
  const words = [];
  for (let i = argument_list.indexOf('--allow'); i >= 0; i = argument_list.indexOf('--allow')) {
    const value = argument_list[i + 1];
    if (value === undefined || value.startsWith('--')) return null;
    argument_list.splice(i, 2);
    words.push(...value.split(',').map((w) => w.trim()).filter(Boolean));
  }
  return words;
}
