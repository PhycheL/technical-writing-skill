/**
 * 查旧文档里已有的 Mermaid 图，每个 Mermaid 页面查两样：
 * 1. 页面的写法：标题（<title>、<h1>）不带图号；样式只来自 assets/，页面里不写 <style>、%%{init}、classDef、style、
 *    linkStyle；引用 assets/ 下的 mermaid.min.js、diagram.js、diagram.css。
 * 2. 图里看得见的字：渲染后取 SVG 里显示的文字，找出放行清单以外的英文词（英文标识、技术产品名等）。
 *    Mermaid 页面里的节点编号本来就是英文，所以只查渲染后看得见的字。以需求编号前缀 XQ 开头的词不算。
 * 目录里别的页面（画图技能画的图）不查，只列出来；它们由画图技能的 render-figures.mjs 查。
 *
 * 用法：node check-mermaid.mjs <页面目录> [文件名关键字] [--allow 词,词]
 * --allow 追加放行的词（项目自己的词、行业缩写），可给几次。
 * 退出码：0 全部通过；1 有页面没通过，或没有要查的 Mermaid 页面；2 命令行或运行环境有错。
 * 运行环境同 render-mermaid.mjs。
 */
import { existsSync, readFileSync, statSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { listMermaidPages, loadMermaidPage, requireAssets, takeAllowWords } from './lib/mermaid.mjs';

/** 图里放行的英文：UML 构造型和片段关键字、通行缩写、运行环境和文件格式的名称 */
const ALLOWED_WORDS = [
  // 构造型、片段关键字
  'actor', 'system', 'component', 'device', 'execution', 'environment', 'enumeration', 'abstract',
  'include', 'extend', 'interface', 'package', 'derived', 'generated', 'alt', 'opt', 'loop', 'break', 'par',
  'else', 'end',
  // 通行缩写
  'TCP', 'UDP', 'CRC', 'XML', 'ID', 'CPU', 'IP', 'IPv4', 'IPv6', 'HTTP', 'HTTPS', 'UML', 'MB',
  // 文件格式和常用软件
  'PNG', 'SVG', 'PDF', 'JSON', 'CSV', 'Word', 'Excel', 'docx', 'xlsx', 'zip', 'ZIP',
  // 运行环境、按键
  'Linux', 'Windows', 'Chrome', 'Edge', 'x86_64', 'aarch64', 'Ctrl', 'Enter',
];
const REQUIREMENT_PREFIX = 'XQ';
const STYLE_PATTERNS = [
  ['<style', /<style/i],
  ['%%{init}', /%%\{\s*init/],
  ['classDef', /^\s*classDef\s/m],
  ['style', /^\s*style\s/m],
  ['linkStyle', /^\s*linkStyle\s/m],
];
const ASSET_REFERENCES = ['src="assets/mermaid.min.js"', 'src="assets/diagram.js"', 'href="assets/diagram.css"'];
const USAGE = '用法：node check-mermaid.mjs <页面目录> [文件名关键字] [--allow 词,词]';

const argument_list = process.argv.slice(2);
const extra_words = takeAllowWords(argument_list);
if (extra_words === null || argument_list.some((a) => a.startsWith('--'))
    || argument_list.length < 1 || argument_list.length > 2) {
  console.error(USAGE);
  process.exit(2);
}
const [source_dir_arg, keyword] = argument_list;
const source_dir = resolve(source_dir_arg);
if (!existsSync(source_dir) || !statSync(source_dir).isDirectory()) {
  console.error(`页面目录不存在：${source_dir}\n${USAGE}`);
  process.exit(2);
}
const allowed = new Set([...ALLOWED_WORDS, ...extra_words]);

const page_module = await loadMermaidPage();
const { pages, others } = listMermaidPages(page_module, source_dir, keyword);
if (others.length > 0) {
  console.log(`不是 Mermaid 页面，不查：${others.join('、')}`);
}
if (pages.length === 0) {
  console.error(`${source_dir} 里没有${keyword ? `文件名含“${keyword}”的` : ''} Mermaid 页面`);
  process.exit(1);
}
requireAssets(source_dir);

/** 页面写法的问题 */
function pageProblems(html_text) {
  const problems = [];
  if (/<(title|h1)>\s*图\s?\d/.test(html_text)) problems.push('标题带了图号：图号只写在文档的图注里');
  for (const [label, pattern] of STYLE_PATTERNS) {
    if (pattern.test(html_text)) problems.push(`有 ${label}：样式只来自 assets/ 下的 diagram.js、diagram.css`);
  }
  for (const reference of ASSET_REFERENCES) {
    if (!html_text.includes(reference)) problems.push(`没有引用 ${reference.split('=')[1]}`);
  }
  return problems;
}

let browser;
let page;
try {
  ({ browser, page } = await page_module.launchDiagramPage({ viewport: { width: 1600, height: 1200 } }));
} catch (error) {
  if (error instanceof page_module.EnvironmentError) {
    console.error(`运行环境有错：${error.message}`);
    process.exit(2);
  }
  throw error;
}

let failure_count = 0;
try {
  for (const html_name of pages) {
    const problems = pageProblems(readFileSync(join(source_dir, html_name), 'utf8'));
    const error_text = await page_module.openDiagram(page, source_dir, html_name);
    if (error_text) {
      problems.push(`渲染失败：${error_text}`);
    } else {
      const texts = await page.evaluate(() => Array.from(
        document.querySelectorAll('.diagram svg text, .diagram svg foreignObject'),
      ).map((element) => element.textContent || ''));
      const words = new Set();
      for (const text of texts) {
        for (const match of text.matchAll(/[A-Za-z][A-Za-z0-9_+]*(?:[./-][A-Za-z0-9_+]+)*/g)) {
          const word = match[0];
          if (!allowed.has(word) && !word.startsWith(REQUIREMENT_PREFIX)) words.add(word);
        }
      }
      if (words.size > 0) problems.push(`图里有放行清单以外的英文：${[...words].join('、')}`);
    }
    if (problems.length > 0) {
      failure_count += 1;
      for (const problem of problems) console.log(`${html_name}：${problem}`);
    }
  }
} finally {
  await browser.close();
}

console.log(failure_count === 0
  ? `通过，共 ${pages.length} 张`
  : `${failure_count} 张图没通过（共 ${pages.length} 张）`);
process.exit(failure_count === 0 ? 0 : 1);
