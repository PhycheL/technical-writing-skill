#!/usr/bin/env node
/**
 * doc-figures 的对照测试：同一批样例定义分别交给旧脚本（ref/ 里投标技术方案与用户手册的版本）和
 * 新脚本（skills/doc-figures/scripts/），比较生成的 HTML、PNG 与压平后的静态 SVG，并跑各脚本的自检；
 * 再查技能目录里不该出现的词。
 *
 * 用法：node tests/doc-figures/run.mjs [--keep] [--png-size-only]
 *   --keep           保留系统临时目录里的输出，便于看图；缺省跑完删掉。
 *   --png-size-only  放宽 PNG 的比较：字节不同时只比尺寸，结果里逐张注明、汇总里写明用了这个开关。缺省要求逐字节相同。
 *
 * 新旧输出除了下面几处有意的改动，必须逐字节相同，PNG 也一样。只有对照图例外：render-figures.mjs --sheet 和
 * check-layers.mjs 拼的 sheet-N.png 只给人一次过目多张图，不是交付物，偶有一级灰度的差别，新旧只比尺寸。
 * 汇总里逐字节比的张数与只比尺寸的对照图张数分开报。
 *   改动 1：浏览器查找只认 FIGURE_PLAYWRIGHT_DIR、FIGURE_BROWSER_CHANNEL；没设变量时自己找系统临时目录下的 figure-playwright，设了就不找
 *   改动 2：层次框图原子框字数缺省 6～10
 *   改动 3：层次框图 --split 给每张图另出单图页面
 *   改动 4：构造型写中文时报错、不生成
 *   改动 5：英文放行词表只留通行缩写，去掉行业词与编程语言名
 *   改动 6：文件头、注释、报错里的路径与技能名
 *   改动 7：层次框图只有一张图时，定义可以不套 diagrams
 *   改动 8：check-layers.mjs 按次序定位各张图，不拿 id 拼选择器，数字开头的图 id 也能截图
 *   改动 9：--split 的单图页面与合并页面是同一个文件时报错，一个文件也不写
 *   改动 10：shot.mjs 的 annotate 等两帧、标注画稳才返回；旧脚本不等，对照时由测试驱动给旧脚本补上同样的等待
 *   改动 11：压平时多图页面不导出：每张图都有单图页面（同名、只放这张图、图 id 与文件名相同）一起压平时打印一行“跳过”，
 *            缺了或对不上就报失败、列出这些图 id；旧脚本只导出第一张、不报。对不上的情形在 tests/doc-output/visio/run_visio.py 里测
 *
 * 技能里有三个 UML 样例照规定改过内容（见 CHANGED_SAMPLE_MAP），不再与原样例相同，改查它们能生成、自检没有问题；
 * 新旧对比仍用原样例作输入。
 *
 * 运行要求：Node、本机 Chrome；playwright-core 装在系统临时目录下的 figure-playwright，或用 FIGURE_PLAYWRIGHT_DIR 指明。
 * 旧脚本用各自的环境变量（FIGURE_*、LAYER_*、SHOT_*）找它；新脚本只在装在别处时才给 FIGURE_PLAYWRIGHT_DIR。
 * 退出码：全部通过为 0，有不通过的为 1，缺运行环境为 2。
 */
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import zlib from 'node:zlib';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(HERE, '../..');
const SKILL = path.join(REPO, 'skills/doc-figures');
const NEW = path.join(SKILL, 'scripts');
const ASSETS = path.join(SKILL, 'assets/examples');
const FIXTURES = path.join(HERE, 'fixtures');
const BID = path.join(REPO, 'ref/bid-technical-proposal');
const OLD = {
  figure: path.join(BID, 'scripts/figure'),
  gantt: path.join(BID, 'scripts/schedule/gen_gantt.mjs'),
  export: path.join(BID, 'scripts/visio/export-html-to-svg.mjs'),
  shot: path.join(REPO, 'ref/user-manual/scripts/shot.mjs'),
};
const UML_NAME_LIST = ['activity-version-publish', 'class-version-model', 'component-version-arch', 'sequence-version-publish', 'state-form-version'];
/** 技能里照规定改过内容的 UML 样例，及改了什么 */
const CHANGED_SAMPLE_MAP = {
  'activity-version-publish': '校验框只写“校验字段与长度规则”，提交由设计人员一侧的“[确认发布]”表达',
  'component-version-arch': '“版本登记”“差异对比”两项内容分两行写，标签放在第 3 段',
  'state-form-version': '待审核经选择伪状态引出“[批准]”“[驳回]”',
};
/** 改动 5 从放行词表里移出的词 */
const REMOVED_WORD_LIST = ['DDS', 'IDL', 'ICD', 'GJB438', 'QoS', 'LSB', 'MSB', 'BCD', 'Java', 'C', 'C++'];

const keep = process.argv.includes('--keep');
const png_size_only = process.argv.includes('--png-size-only');

// ---------- 运行环境 ----------

const DEFAULT_PW_LIST = [path.join(os.tmpdir(), 'figure-playwright'), '/tmp/figure-playwright'];
const pw_dir = process.env.FIGURE_PLAYWRIGHT_DIR || DEFAULT_PW_LIST.find((dir) => fs.existsSync(dir));
if (!pw_dir || !fs.existsSync(pw_dir)) {
  console.error('找不到 playwright-core。在系统临时目录装一份：');
  console.error(`  npm install playwright-core --prefix ${DEFAULT_PW_LIST[0]} --cache ${DEFAULT_PW_LIST[0]}/npm-cache`);
  process.exit(2);
}
const pw_is_default = DEFAULT_PW_LIST.includes(path.resolve(pw_dir));
const channel = process.env.FIGURE_BROWSER_CHANNEL;
const BASE_ENV = Object.fromEntries(
  Object.entries(process.env).filter(([key]) => !/^(FIGURE|LAYER|SHOT)_(PLAYWRIGHT_DIR|BROWSER_CHANNEL)$/.test(key)),
);
const OLD_ENV = {
  ...BASE_ENV,
  FIGURE_PLAYWRIGHT_DIR: pw_dir,
  LAYER_PLAYWRIGHT_DIR: pw_dir,
  SHOT_PLAYWRIGHT_DIR: pw_dir,
  ...(channel ? { FIGURE_BROWSER_CHANNEL: channel, LAYER_BROWSER_CHANNEL: channel, SHOT_BROWSER_CHANNEL: channel } : {}),
};
const NEW_ENV = {
  ...BASE_ENV,
  ...(pw_is_default ? {} : { FIGURE_PLAYWRIGHT_DIR: pw_dir }),
  ...(channel ? { FIGURE_BROWSER_CHANNEL: channel } : {}),
};

const WORK = fs.mkdtempSync(path.join(os.tmpdir(), 'doc-figures-test-'));
const OLD_ROOT = path.join(WORK, 'old');
const NEW_ROOT = path.join(WORK, 'new');
const IN_ROOT = path.join(WORK, 'in');
const CWD = path.join(WORK, 'cwd');
for (const dir of [OLD_ROOT, NEW_ROOT, IN_ROOT, CWD]) fs.mkdirSync(dir, { recursive: true });

// ---------- 小工具 ----------

const result_list = [];
const diff_list = [];
const png_stat = { bytes: 0, differ: 0, sheet: 0 };

/**
 * 记一项检查。
 * @param {string} name 检查项
 * @param {boolean} ok 是否通过
 * @param {string} [note] 说明
 * @returns {boolean} 是否通过
 */
function check(name, ok, note = '') {
  result_list.push({ name, ok, note });
  console.log(`${ok ? '通过  ' : '不通过'}  ${name}${note ? `：${note}` : ''}`);
  return ok;
}

/**
 * 记一处新旧输出的差别，以及它出自哪一处改动。
 * @param {number} change 改动编号
 * @param {string} what 差别
 * @returns {void}
 */
function expectDiff(change, what) {
  diff_list.push({ change, what });
}

/**
 * 用当前的 Node 跑一个脚本。
 * @param {string} script 脚本路径
 * @param {string[]} args 参数
 * @param {object} env 环境变量
 * @returns {{ status: number, stdout: string, stderr: string }} 结果
 */
function run(script, args, env) {
  const result = spawnSync(process.execPath, [script, ...args], { cwd: CWD, env, encoding: 'utf8', timeout: 300000, maxBuffer: 64 * 1024 * 1024 });
  return { status: result.status, stdout: result.stdout || '', stderr: (result.stderr || '') + (result.error ? String(result.error) : '') };
}

/**
 * 把输出里的新旧目录换成同一个记号，便于逐字比较。
 * @param {string} text 输出
 * @returns {string} 换过的输出
 */
function norm(text) {
  return text.split(OLD_ROOT).join('<目录>').split(NEW_ROOT).join('<目录>');
}

/**
 * 新旧两次运行的退出码与输出是否相同。
 * @param {object} a 一次运行
 * @param {object} b 另一次运行
 * @returns {boolean} 是否相同
 */
function sameRun(a, b) {
  return a.status === b.status && norm(a.stdout) === norm(b.stdout) && norm(a.stderr) === norm(b.stderr);
}

/**
 * 输出的最后一行，用作说明。
 * @param {object} result 一次运行
 * @returns {string} 最后一行
 */
function lastLine(result) {
  const line_list = `${result.stdout}\n${result.stderr}`.split('\n').map((line) => line.trim()).filter(Boolean);
  return line_list.at(-1) || '';
}

/**
 * 两个文件是否逐字节相同。
 * @param {string} a 文件
 * @param {string} b 文件
 * @returns {boolean} 是否相同
 */
function sameFile(a, b) {
  return fs.existsSync(a) && fs.existsSync(b) && fs.readFileSync(a).equals(fs.readFileSync(b));
}

/**
 * PNG 的宽高。
 * @param {string} file PNG 文件
 * @returns {[number, number]} 宽与高
 */
function pngSize(file) {
  const buffer = fs.readFileSync(file);
  return [buffer.readUInt32BE(16), buffer.readUInt32BE(20)];
}

/**
 * 比较两张 PNG：要求逐字节相同。加了 --png-size-only 时，字节不同的退回只比尺寸，并注明。
 * @param {string} name 检查项
 * @param {string} a PNG
 * @param {string} b PNG
 * @returns {boolean} 是否通过
 */
function comparePng(name, a, b) {
  if (!fs.existsSync(a) || !fs.existsSync(b)) return check(name, false, '缺 PNG');
  if (sameFile(a, b)) {
    png_stat.bytes += 1;
    return check(name, true, 'PNG 逐字节相同');
  }
  png_stat.differ += 1;
  const [size_a, size_b] = [pngSize(a), pngSize(b)];
  const size_note = `${size_a.join('×')} 与 ${size_b.join('×')}`;
  if (!png_size_only) return check(name, false, `PNG 字节不同（${size_note}）`);
  return check(name, size_a.join() === size_b.join(), `PNG 字节不同，按 --png-size-only 只比了尺寸：${size_note}`);
}

/** 对照图的文件名：render-figures.mjs --sheet 与 check-layers.mjs 拼的 sheet-N.png */
const SHEET_NAME = /^sheet-\d+\.png$/;

/**
 * 比较两张对照图：只比尺寸。对照图只给人一次过目多张图，不是交付物，偶有一级灰度的差别。
 * @param {string} name 检查项
 * @param {string} a PNG
 * @param {string} b PNG
 * @returns {boolean} 是否通过
 */
function compareSheet(name, a, b) {
  if (!fs.existsSync(a) || !fs.existsSync(b)) return check(name, false, '缺 PNG');
  png_stat.sheet += 1;
  const [size_a, size_b] = [pngSize(a), pngSize(b)];
  return check(name, size_a.join() === size_b.join(), `${size_a.join('×')} 与 ${size_b.join('×')}`);
}

/**
 * 解出 PNG 的像素。只认截图脚本出的那种：8 位、RGB 或 RGBA、不隔行。
 * @param {string} file PNG 文件
 * @returns {{ channels: number, pixels: Buffer }} 每像素的通道数与逐行排列的像素
 */
function decodePng(file) {
  const buffer = fs.readFileSync(file);
  const idat_list = [];
  let [width, height, depth, color, interlace] = [0, 0, 0, 0, 0];
  for (let offset = 8; offset < buffer.length; ) {
    const length = buffer.readUInt32BE(offset);
    const type = buffer.toString('ascii', offset + 4, offset + 8);
    const data = buffer.subarray(offset + 8, offset + 8 + length);
    if (type === 'IHDR') [width, height, depth, color, interlace] = [data.readUInt32BE(0), data.readUInt32BE(4), data[8], data[9], data[12]];
    else if (type === 'IDAT') idat_list.push(data);
    else if (type === 'IEND') break;
    offset += 12 + length;
  }
  if (depth !== 8 || ![2, 6].includes(color) || interlace !== 0) throw new Error(`${file}：不支持的 PNG（位深 ${depth}，颜色类型 ${color}，隔行 ${interlace}）`);
  const channels = color === 6 ? 4 : 3;
  const stride = width * channels;
  const raw = zlib.inflateSync(Buffer.concat(idat_list));
  const pixels = Buffer.alloc(stride * height);
  for (let y = 0; y < height; y += 1) {
    const filter = raw[y * (stride + 1)];
    const line = raw.subarray(y * (stride + 1) + 1, (y + 1) * (stride + 1));
    const row = pixels.subarray(y * stride, (y + 1) * stride);
    const prev = y ? pixels.subarray((y - 1) * stride, y * stride) : null;
    for (let x = 0; x < stride; x += 1) {
      const left = x >= channels ? row[x - channels] : 0;
      const up = prev ? prev[x] : 0;
      const up_left = prev && x >= channels ? prev[x - channels] : 0;
      let predictor = 0;
      if (filter === 1) predictor = left;
      else if (filter === 2) predictor = up;
      else if (filter === 3) predictor = (left + up) >> 1;
      else if (filter === 4) {
        const p = left + up - up_left;
        const [pa, pb, pc] = [Math.abs(p - left), Math.abs(p - up), Math.abs(p - up_left)];
        predictor = pa <= pb && pa <= pc ? left : pb <= pc ? up : up_left;
      }
      row[x] = (line[x] + predictor) & 255;
    }
  }
  return { channels, pixels };
}

/**
 * 数 PNG 里标注红（#E02424 一类）的像素。
 * @param {string} file PNG 文件
 * @returns {number} 红色像素数；文件不在时为 -1
 */
function redPixelCount(file) {
  if (!fs.existsSync(file)) return -1;
  const { channels, pixels } = decodePng(file);
  let count = 0;
  for (let index = 0; index < pixels.length; index += channels) {
    if (pixels[index] >= 180 && pixels[index + 1] <= 100 && pixels[index + 2] <= 100) count += 1;
  }
  return count;
}

/**
 * 比较两个目录里某种扩展名的全部文件。
 * @param {string} label 检查项前缀
 * @param {string} dir_a 目录
 * @param {string} dir_b 目录
 * @param {string} ext 扩展名
 * @returns {void}
 */
function compareDir(label, dir_a, dir_b, ext) {
  const listOf = (dir) => (fs.existsSync(dir) ? fs.readdirSync(dir).filter((name) => name.endsWith(ext)).sort() : []);
  const [list_a, list_b] = [listOf(dir_a), listOf(dir_b)];
  check(`${label}：文件清单相同`, list_a.length > 0 && list_a.join() === list_b.join(), `${list_a.length} 个`);
  for (const name of list_a) {
    const [file_a, file_b] = [path.join(dir_a, name), path.join(dir_b, name)];
    if (ext === '.png' && SHEET_NAME.test(name)) compareSheet(`${label}：${name}（对照图只比尺寸）`, file_a, file_b);
    else if (ext === '.png') comparePng(`${label}：${name}`, file_a, file_b);
    else check(`${label}：${name} 逐字节相同`, sameFile(file_a, file_b));
  }
}

/**
 * 取页面里各张层次框图的那一节，按图 id 索引。
 * @param {string} html 页面
 * @returns {Map<string, string>} 图 id 到那一节的 HTML
 */
function sectionMap(html) {
  const map = new Map();
  for (const section of html.match(/<section>[\s\S]*?<\/section>/g) || []) {
    const id = section.match(/class="diagram" id="([^"]+)"/)?.[1];
    if (id) map.set(id, section);
  }
  return map;
}

/**
 * 列出目录下的全部文件（递归）。
 * @param {string} dir 目录
 * @returns {string[]} 文件路径
 */
function walk(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) return walk(full);
    return [full];
  });
}

// ---------- 一、UML 五种图：生成、截图自检、压平 ----------

console.log('\n一、UML 五种图');
// 技能里的样例：没改过的与原样例相同；五个都要能生成、没有“需留意”、自检没有问题
for (const name of UML_NAME_LIST.filter((item) => !CHANGED_SAMPLE_MAP[item])) {
  check(`样例 ${name}.json 与原样例相同`, sameFile(path.join(ASSETS, `${name}.json`), path.join(BID, 'assets/examples', `${name}.json`)));
}
{
  const in_dir = path.join(IN_ROOT, 'uml-asset');
  const out_dir = path.join(NEW_ROOT, 'uml-asset');
  fs.mkdirSync(in_dir, { recursive: true });
  for (const name of UML_NAME_LIST) fs.copyFileSync(path.join(ASSETS, `${name}.json`), path.join(in_dir, `${name}.json`));
  const gen = run(path.join(NEW, 'gen-figure.mjs'), [in_dir, out_dir], NEW_ENV);
  const render = run(path.join(NEW, 'render-figures.mjs'), [out_dir], NEW_ENV);
  // gen-figure 先打印“名称：种类……”一行，它的“需留意”缩进列在下面
  const notice_map = new Map();
  let current = '';
  for (const line of gen.stdout.split('\n')) {
    const name = line.match(/^([\w-]+)：/)?.[1];
    if (name) current = name;
    else if (/^\s+需留意/.test(line)) notice_map.set(current, (notice_map.get(current) || 0) + 1);
  }
  for (const name of UML_NAME_LIST) {
    const notice_count = notice_map.get(name) || 0;
    const render_ok = render.stdout.split('\n').some((line) => line.startsWith(`${name}.html：`) && line.endsWith('没有问题'));
    const changed = CHANGED_SAMPLE_MAP[name] ? `（照规定改过：${CHANGED_SAMPLE_MAP[name]}）` : '';
    check(`样例 ${name}.json 能生成、自检没有问题${changed}`, gen.status === 0 && notice_count === 0 && render_ok, `需留意 ${notice_count} 处`);
  }
}
const uml_set_list = [
  { key: 'uml-bid', src: path.join(BID, 'assets/examples'), must_pass: true },
  { key: 'uml-sub', src: path.join(REPO, 'ref/subsystem-design/assets/examples'), must_pass: false },
];
for (const set of uml_set_list) {
  const in_dir = path.join(IN_ROOT, set.key);
  fs.mkdirSync(in_dir, { recursive: true });
  for (const name of UML_NAME_LIST) fs.copyFileSync(path.join(set.src, `${name}.json`), path.join(in_dir, `${name}.json`));
  const [out_old, out_new] = [path.join(OLD_ROOT, set.key), path.join(NEW_ROOT, set.key)];

  const gen_old = run(path.join(OLD.figure, 'gen-figure.mjs'), [in_dir, out_old], OLD_ENV);
  const gen_new = run(path.join(NEW, 'gen-figure.mjs'), [in_dir, out_new], NEW_ENV);
  check(`${set.key} gen-figure：退出码与输出相同`, sameRun(gen_old, gen_new), `退出码 ${gen_new.status}`);
  if (set.must_pass) check(`${set.key} gen-figure：定义检查没有错误`, gen_new.status === 0, lastLine(gen_new));
  else if (gen_new.status !== 0) {
    const error_line = `${gen_new.stdout}\n${gen_new.stderr}`.split('\n').find((line) => line.includes('错误：')) || '';
    console.log(`        说明：${set.key} 里有定义被拒，新旧相同：${error_line.trim()}`);
  }
  compareDir(`${set.key} HTML`, out_old, out_new, '.html');

  const [sheet_old, sheet_new] = [path.join(OLD_ROOT, `${set.key}-sheet`), path.join(NEW_ROOT, `${set.key}-sheet`)];
  const render_old = run(path.join(OLD.figure, 'render-figures.mjs'), [out_old, '--sheet', sheet_old], OLD_ENV);
  const render_new = run(path.join(NEW, 'render-figures.mjs'), [out_new, '--sheet', sheet_new], NEW_ENV);
  check(`${set.key} render-figures：退出码与自检输出相同`, sameRun(render_old, render_new), lastLine(render_new));
  if (set.must_pass) check(`${set.key} render-figures：自检没有问题`, render_new.status === 0, lastLine(render_new));
  compareDir(`${set.key} PNG`, out_old, out_new, '.png');
  compareDir(`${set.key} 对照图`, sheet_old, sheet_new, '.png');

  const [svg_old, svg_new] = [path.join(OLD_ROOT, `${set.key}-svg`), path.join(NEW_ROOT, `${set.key}-svg`)];
  const export_old = run(OLD.export, [out_old, svg_old], OLD_ENV);
  const export_new = run(path.join(NEW, 'export-html-to-svg.mjs'), [out_new, svg_new], NEW_ENV);
  check(`${set.key} 压平：退出码与输出相同`, sameRun(export_old, export_new) && export_new.status === 0, lastLine(export_new));
  compareDir(`${set.key} 静态 SVG`, svg_old, svg_new, '.html');
}

// ---------- 二、改动 4：构造型写中文 ----------

console.log('\n二、改动 4：构造型写中文');
{
  const in_dir = path.join(FIXTURES, 'stereotype-cn');
  const [out_old, out_new] = [path.join(OLD_ROOT, 'stereotype-cn'), path.join(NEW_ROOT, 'stereotype-cn')];
  const gen_old = run(path.join(OLD.figure, 'gen-figure.mjs'), [in_dir, out_old], OLD_ENV);
  const gen_new = run(path.join(NEW, 'gen-figure.mjs'), [in_dir, out_new], NEW_ENV);
  const html_count = (dir) => (fs.existsSync(dir) ? fs.readdirSync(dir).filter((name) => name.endsWith('.html')).length : 0);
  check('旧脚本照常生成三张图', gen_old.status === 0 && html_count(out_old) === 3, `退出码 ${gen_old.status}`);
  const error_count = (`${gen_new.stdout}${gen_new.stderr}`.match(/构造型“[^”]+”是中文/g) || []).length;
  const ok = check('新脚本逐个报出、不生成', gen_new.status === 1 && html_count(out_new) === 0 && error_count === 5, `退出码 ${gen_new.status}，报出 ${error_count} 处（节点、分组、参与者、类）`);
  if (ok) expectDiff(4, '中文构造型的组件节点、组件分组、时序参与者、类：旧脚本生成，新脚本报错、退出码 1');
}

// ---------- 三、改动 5：英文放行词表 ----------

console.log('\n三、改动 5：英文放行词表');
{
  const in_dir = path.join(FIXTURES, 'allow-list');
  const [out_old, out_new] = [path.join(OLD_ROOT, 'allow-list'), path.join(NEW_ROOT, 'allow-list')];
  const gen_old = run(path.join(OLD.figure, 'gen-figure.mjs'), [in_dir, out_old], OLD_ENV);
  const gen_new = run(path.join(NEW, 'gen-figure.mjs'), [in_dir, out_new], NEW_ENV);
  check('生成：退出码与输出相同', sameRun(gen_old, gen_new), `退出码 ${gen_new.status}`);
  compareDir('allow-list HTML', out_old, out_new, '.html');
  const render_old = run(path.join(OLD.figure, 'render-figures.mjs'), [out_old], OLD_ENV);
  const render_new = run(path.join(NEW, 'render-figures.mjs'), [out_new], NEW_ENV);
  const word_line = render_new.stdout.split('\n').find((line) => line.includes('不在放行清单里的英文')) || '';
  const word_list = (word_line.match(/英文：(.+)（/)?.[1] || '').split('、').filter(Boolean);
  check('旧词表放行这些词', !render_old.stdout.includes('不在放行清单里的英文'), lastLine(render_old));
  const ok = check(
    '新词表报出移出的词，CRC 照常放行',
    render_new.status === 1 && [...word_list].sort().join() === [...REMOVED_WORD_LIST].sort().join(),
    word_list.join('、'),
  );
  if (ok) expectDiff(5, `render-figures 对 ${REMOVED_WORD_LIST.join('、')} 报“不在放行清单里的英文”，退出码 1`);
  const render_allow = run(path.join(NEW, 'render-figures.mjs'), [out_new, '--allow', REMOVED_WORD_LIST.join(',')], NEW_ENV);
  check('新脚本加 --allow 后与旧脚本相同', sameRun(render_old, render_allow), lastLine(render_allow));
  compareDir('allow-list PNG', out_old, out_new, '.png');
}

// ---------- 四、层次框图：生成、单图页面、出图检查、压平 ----------

console.log('\n四、层次框图');
{
  const rules_text = fs.readFileSync(path.join(REPO, 'ref/layer-diagram/references/rules.md'), 'utf8');
  const rules_example = JSON.parse(rules_text.match(/## 6 定义的写法[\s\S]*?```json\n([\s\S]*?)\n```/)[1]);
  const rules_path = path.join(IN_ROOT, 'layers-rules.json');
  fs.writeFileSync(rules_path, JSON.stringify({ title: '层次框图规则里的例子', diagrams: [rules_example] }, null, 2));

  // 样例与新规则里的定义例子是同一张图
  const new_rules_text = fs.readFileSync(path.join(SKILL, 'references/layers/rules.md'), 'utf8');
  const new_rules_example = JSON.parse(new_rules_text.match(/## 6 定义的写法[\s\S]*?```json\n([\s\S]*?)\n```/)[1]);
  const asset = JSON.parse(fs.readFileSync(path.join(ASSETS, 'layers-example.json'), 'utf8'));
  check('样例 layers-example.json 就是规则第 6 节的定义例子', JSON.stringify(asset.diagrams) === JSON.stringify([new_rules_example]));

  // short_list：5 个字、应当报“框名字数不在 6～10 之间”的框名；各定义里 6 个字的框名一个也不该报
  const case_list = [
    { key: 'layers-rules', file: rules_path, short_list: [] },
    { key: 'layers-asset', file: path.join(ASSETS, 'layers-example.json'), short_list: [] },
    { key: 'layers-multi', file: path.join(FIXTURES, 'layers-multi.json'), short_list: ['指标库维护'] },
  ];
  /**
   * 定义里全部原子框的名字（含侧栏），字数照 gen-layers 的数法：去掉空格后的字符数。
   * @param {object} definition 层次框图定义
   * @returns {Array<{ name: string, length: number }>} 框名与字数
   */
  const atomsOf = (definition) => {
    const layer_list = definition.diagrams.flatMap((diagram) => [...diagram.layers, ...(diagram.side?.layers || [])]);
    return layer_list.flatMap((layer) => (layer.zones || []).flatMap((zone) => zone.atoms)).map((name) => ({ name, length: [...name.replace(/\s/g, '')].length }));
  };
  for (const { key, file, short_list } of case_list) {
    const definition = JSON.parse(fs.readFileSync(file, 'utf8'));
    const id_list = definition.diagrams.map((diagram, index) => diagram.id || `diagram-${index + 1}`);
    const [dir_old, dir_new] = [path.join(OLD_ROOT, key), path.join(NEW_ROOT, key)];
    fs.mkdirSync(dir_old, { recursive: true });
    fs.mkdirSync(dir_new, { recursive: true });
    const [page_old, page_new, page_plain] = [path.join(dir_old, 'page.html'), path.join(dir_new, 'page.html'), path.join(dir_new, 'page-plain.html')];
    const split_dir = path.join(dir_new, 'split');

    const gen_old = run(path.join(OLD.figure, 'gen-layers.mjs'), [file, page_old], OLD_ENV);
    const gen_new = run(path.join(NEW, 'gen-layers.mjs'), [file, page_new, '--split', split_dir], NEW_ENV);
    const gen_plain = run(path.join(NEW, 'gen-layers.mjs'), [file, page_plain], NEW_ENV);
    check(`${key} 合并页面与旧脚本逐字节相同`, gen_new.status === 0 && sameFile(page_old, page_new), `退出码 ${gen_new.status}`);
    check(`${key} 不加 --split 的用法照旧`, gen_plain.status === 0 && sameFile(page_old, page_plain));

    // 自检输出：去掉单图页面那几行（改动 3）与字数提示（改动 2）后与旧脚本相同
    const old_line_list = norm(gen_old.stdout).trim().split('\n');
    const new_line_list = norm(gen_new.stdout).trim().split('\n');
    const split_line_list = new_line_list.filter((line) => line.startsWith('已生成单图页面'));
    const length_line_list = new_line_list.filter((line) => line.includes('框名字数不在 6～10 之间'));
    const strip = (line_list) => line_list.filter((line) => !line.startsWith('已生成单图页面') && !line.includes('框名字数不在') && !line.startsWith('自检：'));
    check(`${key} 自检输出除改动 2、3 外与旧脚本相同`, strip(old_line_list).join('\n') === strip(new_line_list).join('\n') && split_line_list.length === id_list.length);
    if (split_line_list.length) expectDiff(3, `${key}：gen-layers 多打印 ${split_line_list.length} 行“已生成单图页面”`);
    {
      const reported_list = length_line_list.flatMap((line) => line.split('：').at(-1).trim().split('、'));
      const six_list = atomsOf(definition).filter(({ length }) => length === 6).map(({ name }) => name);
      const old_has = old_line_list.some((line) => line.includes('框名字数不在'));
      check(
        `${key} 字数提示只报 5 个字的框名，6 个字的不报，旧脚本不报`,
        reported_list.join('、') === short_list.join('、') && !six_list.some((name) => reported_list.includes(name)) && !old_has,
        `报了：${reported_list.join('、') || '没有'}；定义里 6 个字的框名 ${six_list.length} 个`,
      );
      if (length_line_list.length) expectDiff(2, `${key}：新脚本多一行“${length_line_list[0].trim()}”，末行的需留意计数随之加 1`);
    }

    // 单图页面：每张图一个文件，其中那一节与合并页面里的相同，没有导航
    const combined = sectionMap(fs.readFileSync(page_new, 'utf8'));
    for (const id of id_list) {
      const split_path = path.join(split_dir, `${id}.html`);
      const split_html = fs.existsSync(split_path) ? fs.readFileSync(split_path, 'utf8') : '';
      const split_sections = sectionMap(split_html);
      check(
        `${key} 单图页面 ${id}.html 只含这张图、与合并页面里的一节相同`,
        split_sections.size === 1 && split_sections.get(id) === combined.get(id) && !split_html.includes('<nav>'),
      );
    }

    // 出图检查：新旧对比，单图页面各查一次
    const [check_old, check_new] = [path.join(dir_old, 'check'), path.join(dir_new, 'check')];
    const layer_old = run(path.join(OLD.figure, 'check-layers.mjs'), [page_old, check_old], OLD_ENV);
    const layer_new = run(path.join(NEW, 'check-layers.mjs'), [page_new, check_new], NEW_ENV);
    check(`${key} check-layers：退出码与输出相同`, sameRun(layer_old, layer_new), lastLine(layer_new));
    check(`${key} check-layers：出图检查没有问题`, layer_new.status === 0, lastLine(layer_new));
    compareDir(`${key} 出图检查 PNG`, check_old, check_new, '.png');
    // 图在两个页面里的纵向位置不同，小数像素的取整可能让截图的高差 1 个 CSS 像素（2 倍图上 2 个像素）
    for (const id of id_list) {
      const split_check = path.join(dir_new, `check-split-${id}`);
      const split_run = run(path.join(NEW, 'check-layers.mjs'), [path.join(split_dir, `${id}.html`), split_check], NEW_ENV);
      const png = path.join(split_check, `${id}.png`);
      const [split_size, combined_size] = [fs.existsSync(png) ? pngSize(png) : [0, 0], pngSize(path.join(check_new, `${id}.png`))];
      const close = split_size[0] === combined_size[0] && Math.abs(split_size[1] - combined_size[1]) <= 2;
      check(
        `${key} 单图页面 ${id}.html 出图检查没有问题，${id}.png 与合并页面截的同宽、高差不过 1 个 CSS 像素`,
        split_run.status === 0 && close,
        `${split_size.join('×')} 与 ${combined_size.join('×')}`,
      );
    }

    // 压平：合并页面新旧对比（多图的合并页面见改动 11）；单图页面各压一次
    const [svg_old, svg_new, svg_split] = [path.join(dir_old, 'svg'), path.join(dir_new, 'svg'), path.join(dir_new, 'svg-split')];
    const export_old = run(OLD.export, [page_old, svg_old], OLD_ENV);
    const export_new = run(path.join(NEW, 'export-html-to-svg.mjs'), [page_new, svg_new], NEW_ENV);
    const shape_of = (text, name) => text.split('\n').find((line) => line.startsWith(name))?.replace(/^\S+ /, '') || '';
    if (id_list.length === 1) {
      check(`${key} 压平合并页面：退出码与输出相同`, sameRun(export_old, export_new) && export_new.status === 0, lastLine(export_new));
      compareDir(`${key} 静态 SVG`, svg_old, svg_new, '.html');
    } else {
      // 改动 11：单独压平多图页面报失败；与全部单图页面一起压平时跳过它；缺一张单图页面时报出缺的那张
      const lone_ok = check(
        `${key} 单独压平多图页面：报失败、列出缺单图页面的图 id、退出码 1、不写文件`,
        export_new.status === 1 && export_new.stderr.includes(`失败 page.html: 多图页面，缺这些图的单图页面：${id_list.join('、')}。`)
          && !fs.existsSync(path.join(svg_new, 'page.html')),
        export_new.stderr.trim().split('\n')[0],
      );
      if (lone_ok) expectDiff(11, `${key}：单独压平多图页面，旧脚本只导出第一张图（${shape_of(export_old.stdout, 'page.html')}）、退出码 ${export_old.status}；新脚本报失败、退出码 1`);
      const [together_dir, svg_together, part_dir, svg_part] = ['together', 'svg-together', 'part', 'svg-part'].map((name) => path.join(dir_new, name));
      for (const dir of [together_dir, part_dir]) {
        fs.mkdirSync(dir, { recursive: true });
        fs.copyFileSync(page_new, path.join(dir, 'page.html'));
      }
      for (const id of id_list) fs.copyFileSync(path.join(split_dir, `${id}.html`), path.join(together_dir, `${id}.html`));
      fs.copyFileSync(path.join(split_dir, `${id_list[0]}.html`), path.join(part_dir, `${id_list[0]}.html`));
      const together = run(path.join(NEW, 'export-html-to-svg.mjs'), [together_dir, svg_together], NEW_ENV);
      const skip_line_list = together.stdout.split('\n').filter((line) => line.startsWith('跳过 '));
      const together_ok = check(
        `${key} 多图页面与它的全部单图页面一起压平：只为多图页面打一行“跳过”，各单图页面都导出，退出码 0`,
        together.status === 0 && skip_line_list.length === 1 && skip_line_list[0].startsWith('跳过 page.html: 多图页面')
          && !fs.existsSync(path.join(svg_together, 'page.html')) && id_list.every((id) => fs.existsSync(path.join(svg_together, `${id}.html`))),
        skip_line_list[0] || lastLine(together),
      );
      if (together_ok) expectDiff(11, `${key}：多图页面与单图页面一起压平，新脚本多一行“${skip_line_list[0]}”，末行加“跳过 1 个多图页面”`);
      const part = run(path.join(NEW, 'export-html-to-svg.mjs'), [part_dir, svg_part], NEW_ENV);
      check(
        `${key} 缺一张单图页面时报失败，只列缺的那张，有的那张照常导出，退出码 1`,
        part.status === 1 && part.stderr.includes(`缺这些图的单图页面：${id_list.slice(1).join('、')}。`)
          && fs.existsSync(path.join(svg_part, `${id_list[0]}.html`)) && !fs.existsSync(path.join(svg_part, 'page.html')),
        part.stderr.trim().split('\n')[0],
      );
    }
    const export_split = run(path.join(NEW, 'export-html-to-svg.mjs'), [split_dir, svg_split], NEW_ENV);
    const first_shape = shape_of(export_old.stdout, 'page.html');
    const split_ok = id_list.every((id) => fs.existsSync(path.join(svg_split, `${id}.html`)) && shape_of(export_split.stdout, `${id}.html`).startsWith('[layer-diagram]'));
    check(
      `${key} 压平单图页面：每张图都压平了，第一张的尺寸与图元数同合并页面`,
      export_split.status === 0 && split_ok && shape_of(export_split.stdout, `${id_list[0]}.html`) === first_shape,
      first_shape,
    );
  }
  // 单图页面以图 id 作文件名：id 重复时停下
  const dup_path = path.join(IN_ROOT, 'layers-dup.json');
  const dup_definition = JSON.parse(fs.readFileSync(path.join(FIXTURES, 'layers-multi.json'), 'utf8'));
  dup_definition.diagrams[1].id = dup_definition.diagrams[0].id;
  fs.writeFileSync(dup_path, JSON.stringify(dup_definition));
  const dup_run = run(path.join(NEW, 'gen-layers.mjs'), [dup_path, path.join(NEW_ROOT, 'dup.html'), '--split', path.join(NEW_ROOT, 'dup-split')], NEW_ENV);
  check('--split 遇到重复的图 id 时报错停下', dup_run.status === 2 && dup_run.stderr.includes('图的 id 重复'), dup_run.stderr.trim());

  // 改动 7：只有一张图时不套 diagrams，与套了的输出相同；两样都没有时报错
  {
    const bare = JSON.parse(fs.readFileSync(path.join(ASSETS, 'layers-example.json'), 'utf8')).diagrams[0];
    const bare_path = path.join(IN_ROOT, 'layers-bare.json');
    const wrapped_path = path.join(IN_ROOT, 'layers-wrapped.json');
    fs.writeFileSync(bare_path, JSON.stringify(bare, null, 2));
    fs.writeFileSync(wrapped_path, JSON.stringify({ title: bare.title, diagrams: [bare] }, null, 2));
    const [bare_page, wrapped_page, old_page] = [path.join(NEW_ROOT, 'bare', 'page.html'), path.join(NEW_ROOT, 'wrapped', 'page.html'), path.join(OLD_ROOT, 'bare', 'page.html')];
    const bare_run = run(path.join(NEW, 'gen-layers.mjs'), [bare_path, bare_page], NEW_ENV);
    const wrapped_run = run(path.join(NEW, 'gen-layers.mjs'), [wrapped_path, wrapped_page], NEW_ENV);
    const same_output = bare_run.stdout.split(bare_page).join('<页面>') === wrapped_run.stdout.split(wrapped_page).join('<页面>');
    const ok = check(
      '只有一张图、不套 diagrams 的定义能生成，页面和输出与套了 diagrams 的相同',
      bare_run.status === 0 && sameFile(bare_page, wrapped_page) && same_output,
      `退出码 ${bare_run.status}`,
    );
    const old_run = run(path.join(OLD.figure, 'gen-layers.mjs'), [bare_path, old_page], OLD_ENV);
    const old_error = `${old_run.stderr}`.split('\n').find((line) => /Error/.test(line))?.trim() || lastLine(old_run);
    if (ok) expectDiff(7, `不套 diagrams 的单图定义：旧脚本退出码 ${old_run.status}（${old_error}），新脚本当作一张图生成`);

    const neither_path = path.join(IN_ROOT, 'layers-neither.json');
    fs.writeFileSync(neither_path, JSON.stringify({ title: '既没有 diagrams 也没有 layers' }));
    const neither_page = path.join(NEW_ROOT, 'neither', 'page.html');
    const neither_run = run(path.join(NEW, 'gen-layers.mjs'), [neither_path, neither_page], NEW_ENV);
    check(
      '顶层既没有 diagrams 也没有 layers 时报一行中文错误、退出码 2、不写文件',
      neither_run.status === 2 && neither_run.stderr.trim().split('\n').length === 1 && neither_run.stderr.includes('顶层要有 diagrams') && !fs.existsSync(neither_page),
      neither_run.stderr.trim(),
    );
  }

  // 改动 8：数字开头的图 id（如 3-7）照常截图
  {
    const definition = JSON.parse(fs.readFileSync(path.join(ASSETS, 'layers-example.json'), 'utf8'));
    definition.diagrams[0].id = '3-7';
    const digit_path = path.join(IN_ROOT, 'layers-digit.json');
    fs.writeFileSync(digit_path, JSON.stringify(definition, null, 2));
    const [dir_old, dir_new] = [path.join(OLD_ROOT, 'digit'), path.join(NEW_ROOT, 'digit')];
    const gen_old = run(path.join(OLD.figure, 'gen-layers.mjs'), [digit_path, path.join(dir_old, 'page.html')], OLD_ENV);
    const gen_new = run(path.join(NEW, 'gen-layers.mjs'), [digit_path, path.join(dir_new, 'page.html'), '--split', path.join(dir_new, 'split')], NEW_ENV);
    const check_old = run(path.join(OLD.figure, 'check-layers.mjs'), [path.join(dir_old, 'page.html'), path.join(dir_old, 'check')], OLD_ENV);
    const check_new = run(path.join(NEW, 'check-layers.mjs'), [path.join(dir_new, 'page.html'), path.join(dir_new, 'check')], NEW_ENV);
    const check_split = run(path.join(NEW, 'check-layers.mjs'), [path.join(dir_new, 'split', '3-7.html'), path.join(dir_new, 'check-split')], NEW_ENV);
    const ok = check(
      '图 id 为 3-7 时，check-layers.mjs 在合并页面和单图页面上都截出 3-7.png、没有问题',
      gen_old.status === 0 && gen_new.status === 0 && check_new.status === 0 && check_split.status === 0
        && fs.existsSync(path.join(dir_new, 'check', '3-7.png')) && fs.existsSync(path.join(dir_new, 'check-split', '3-7.png')),
      `${lastLine(check_new)}；${lastLine(check_split)}`,
    );
    const old_error = check_old.stderr.split('\n').find((line) => /Error/.test(line))?.trim() || lastLine(check_old);
    if (ok) expectDiff(8, `图 id 3-7：旧 check-layers.mjs 退出码 ${check_old.status}（${old_error}），新脚本截出 3-7.png`);
  }

  // 改动 9：合并页面与某张图的单图页面是同一个文件时报错，一个文件也不写
  {
    const clash_dir = path.join(NEW_ROOT, 'clash');
    const clash_run = run(path.join(NEW, 'gen-layers.mjs'), [path.join(FIXTURES, 'layers-multi.json'), path.join(clash_dir, 'tool-a.html'), '--split', clash_dir], NEW_ENV);
    const written = fs.existsSync(clash_dir) ? fs.readdirSync(clash_dir) : [];
    const ok = check(
      '合并页面写成 <--split 目录>/<图 id>.html 时报错、退出码 2、一个文件也不写',
      clash_run.status === 2 && clash_run.stderr.includes('同一个文件') && written.length === 0,
      clash_run.stderr.trim(),
    );
    if (ok) expectDiff(9, '--split 时合并页面与某张图的单图页面同路径：报错、退出码 2，不写任何文件');
  }
}

// ---------- 五、组成图与甘特图：生成（含自检与截图）、压平 ----------

console.log('\n五、组成图与甘特图');
{
  const composition_ref = path.join(BID, 'assets/examples/composition-example.json');
  const composition_asset = path.join(ASSETS, 'composition-example.json');
  check(
    '样例 composition-example.json 只把“密级访问控制”换成“角色访问控制”',
    fs.readFileSync(composition_asset, 'utf8') === fs.readFileSync(composition_ref, 'utf8').replace('"密级访问控制"', '"角色访问控制"'),
  );
  const schedule_ref = path.join(BID, 'assets/examples/schedule-example.json');
  check('样例 schedule-example.json 与原样例相同', sameFile(path.join(ASSETS, 'schedule-example.json'), schedule_ref));

  const case_list = [
    { key: 'composition', old_script: path.join(OLD.figure, 'gen-composition.mjs'), new_script: path.join(NEW, 'gen-composition.mjs'), input: composition_ref, asset: composition_asset },
    { key: 'gantt', old_script: OLD.gantt, new_script: path.join(NEW, 'gen_gantt.mjs'), input: schedule_ref, asset: path.join(ASSETS, 'schedule-example.json') },
  ];
  for (const item of case_list) {
    const [dir_old, dir_new] = [path.join(OLD_ROOT, item.key), path.join(NEW_ROOT, item.key)];
    const html_name = `${item.key}.html`;
    const gen_old = run(item.old_script, [item.input, path.join(dir_old, html_name), '--png', path.join(dir_old, `${item.key}.png`)], OLD_ENV);
    const gen_new = run(item.new_script, [item.input, path.join(dir_new, html_name), '--png', path.join(dir_new, `${item.key}.png`)], NEW_ENV);
    check(`${item.key} 生成与自检：退出码与输出相同`, sameRun(gen_old, gen_new), lastLine(gen_new));
    check(`${item.key} 自检没有告警`, gen_new.status === 0, `退出码 ${gen_new.status}`);
    check(`${item.key} HTML 逐字节相同`, sameFile(path.join(dir_old, html_name), path.join(dir_new, html_name)));
    comparePng(`${item.key} PNG`, path.join(dir_old, `${item.key}.png`), path.join(dir_new, `${item.key}.png`));
    const [svg_old, svg_new] = [path.join(dir_old, 'svg'), path.join(dir_new, 'svg')];
    const export_old = run(OLD.export, [path.join(dir_old, html_name), svg_old], OLD_ENV);
    const export_new = run(path.join(NEW, 'export-html-to-svg.mjs'), [path.join(dir_new, html_name), svg_new], NEW_ENV);
    check(`${item.key} 压平：退出码与输出相同`, sameRun(export_old, export_new) && export_new.status === 0, lastLine(export_new));
    compareDir(`${item.key} 静态 SVG`, svg_old, svg_new, '.html');
    const asset_run = run(item.new_script, [item.asset, path.join(dir_new, 'asset', html_name)], NEW_ENV);
    check(`${item.key} 用技能里的样例出图，自检没有告警`, asset_run.status === 0 && fs.existsSync(path.join(dir_new, 'asset', `${item.key}.png`)), lastLine(asset_run));
  }
}

// ---------- 六、截图标注 ----------

console.log('\n六、截图标注');
{
  const page = path.join(ASSETS, 'shot-example.html');
  const driver = path.join(FIXTURES, 'shot-driver.mjs');
  const [png_old, png_new] = [path.join(OLD_ROOT, 'shot', 'shot.png'), path.join(NEW_ROOT, 'shot', 'shot.png')];
  // 改动 10：旧脚本的 annotate 不等标注画稳，由驱动补上两帧等待（--settle）；新脚本照使用者的写法跑，不加
  const shot_old = run(driver, [OLD.shot, page, png_old, '--settle'], OLD_ENV);
  const shot_new = run(driver, [path.join(NEW, 'shot.mjs'), page, png_new], NEW_ENV);
  check('shot.mjs 新旧都截得出', shot_old.status === 0 && shot_new.status === 0, `${lastLine(shot_old)}；${lastLine(shot_new)}`);
  if (comparePng('shot.mjs 标注截图（旧脚本由驱动补等两帧）', png_old, png_new)) {
    expectDiff(10, 'shot.mjs 的 annotate 等两帧、标注画稳才返回；旧脚本不等，偶尔截到没画稳的一帧（红框圆角几个像素的抗锯齿不同）。对照时驱动给旧脚本补上同样的等待，新旧逐字节相同');
  }
  // 标注真的画上了：同一块区域不标注时截一张，标注截图里有标注红、与它不同，不标注的没有
  const png_plain = path.join(NEW_ROOT, 'shot', 'plain.png');
  const shot_plain = run(driver, [path.join(NEW, 'shot.mjs'), page, png_plain, '--plain'], NEW_ENV);
  const [red_new, red_plain] = [redPixelCount(png_new), redPixelCount(png_plain)];
  check(
    'shot.mjs 标注截图里有标注：红色像素多于 0，与不标注的截图不同；不标注的截图没有红色像素',
    shot_plain.status === 0 && red_new > 0 && red_plain === 0 && !sameFile(png_new, png_plain),
    `红色像素：标注的 ${red_new}，不标注的 ${red_plain}`,
  );
  const example_png = path.join(NEW_ROOT, 'shot', 'example.png');
  const example_run = run(path.join(ASSETS, 'shot-example.mjs'), [example_png], NEW_ENV);
  check('样例 shot-example.mjs 跑得通', example_run.status === 0 && fs.existsSync(example_png), lastLine(example_run));
  comparePng('样例截图与对照截图相同', example_png, png_new);
}

// ---------- 七、改动 1：浏览器的查找 ----------

console.log('\n七、改动 1：浏览器的查找');
if (fs.existsSync('/tmp/figure-playwright') && !DEFAULT_PW_LIST[0].startsWith('/tmp/')) {
  console.log('        跳过：/tmp/figure-playwright 存在，造不出找不到的情形');
} else {
  const empty_tmp = path.join(WORK, 'empty-tmp');
  const lost_dir = path.join(WORK, 'lost');
  fs.mkdirSync(empty_tmp, { recursive: true });
  // 系统临时目录换成空目录，只留旧的环境变量：新脚本应当找不到，报错里只提 FIGURE_PLAYWRIGHT_DIR
  const LOST_ENV = { ...BASE_ENV, TMPDIR: empty_tmp, LAYER_PLAYWRIGHT_DIR: pw_dir, SHOT_PLAYWRIGHT_DIR: pw_dir };
  const FOUND_ENV = { ...BASE_ENV, TMPDIR: empty_tmp, FIGURE_PLAYWRIGHT_DIR: pw_dir, ...(channel ? { FIGURE_BROWSER_CHANNEL: channel } : {}) };
  const layer_page = path.join(NEW_ROOT, 'layers-asset', 'page.html');
  const case_list = [
    { name: 'render-figures.mjs', script: path.join(NEW, 'render-figures.mjs'), args: [path.join(NEW_ROOT, 'uml-bid')] },
    { name: 'check-layers.mjs', script: path.join(NEW, 'check-layers.mjs'), args: [layer_page, path.join(lost_dir, 'check')] },
    { name: 'gen-composition.mjs', script: path.join(NEW, 'gen-composition.mjs'), args: [path.join(ASSETS, 'composition-example.json'), path.join(lost_dir, 'c.html')] },
    { name: 'gen_gantt.mjs', script: path.join(NEW, 'gen_gantt.mjs'), args: [path.join(ASSETS, 'schedule-example.json'), path.join(lost_dir, 'g.html')] },
    { name: 'export-html-to-svg.mjs', script: path.join(NEW, 'export-html-to-svg.mjs'), args: [layer_page, path.join(lost_dir, 'svg')] },
    { name: 'shot.mjs', script: path.join(FIXTURES, 'shot-driver.mjs'), args: [path.join(NEW, 'shot.mjs'), path.join(ASSETS, 'shot-example.html'), path.join(lost_dir, 'shot.png')] },
  ];
  for (const item of case_list) {
    const lost = run(item.script, item.args, LOST_ENV);
    const text = lost.stdout + lost.stderr;
    check(
      `${item.name}：只设旧变量时找不到，报错只提 FIGURE_PLAYWRIGHT_DIR 并给出安装命令`,
      lost.status !== 0 && text.includes('FIGURE_PLAYWRIGHT_DIR') && text.includes('npm install playwright-core') && !/LAYER_|SHOT_/.test(text),
      `退出码 ${lost.status}`,
    );
  }
  for (const item of case_list.filter(({ name }) => ['check-layers.mjs', 'shot.mjs'].includes(name))) {
    const args = item.args.map((arg) => arg.replace(lost_dir, path.join(lost_dir, 'found')));
    const found = run(item.script, args, FOUND_ENV);
    check(`${item.name}：设了 FIGURE_PLAYWRIGHT_DIR 就找得到`, found.status === 0, lastLine(found));
  }
  if (pw_is_default) check('新脚本没设任何环境变量也找得到（第一至六节都这样跑）', true);
  expectDiff(1, 'check-layers.mjs 找不到 Playwright 时退出码由 1（未捕获的异常）改为 2，报错改为统一的说明；LAYER_*、SHOT_* 不再起作用');

  // 设了 FIGURE_PLAYWRIGHT_DIR 却指错时，不退回系统临时目录去找。系统临时目录换成一个装着 figure-playwright 的目录，
  // 先确认不设变量时找得到它，再把变量指向一个空目录，应当找不到
  const fake_tmp = path.join(WORK, 'fake-tmp');
  const bogus_dir = path.join(WORK, 'bogus-playwright');
  fs.mkdirSync(fake_tmp, { recursive: true });
  fs.mkdirSync(bogus_dir, { recursive: true });
  fs.symlinkSync(path.resolve(pw_dir), path.join(fake_tmp, 'figure-playwright'), 'dir');
  const channel_env = channel ? { FIGURE_BROWSER_CHANNEL: channel } : {};
  const check_layers = path.join(NEW, 'check-layers.mjs');
  const unset_run = run(check_layers, [layer_page, path.join(lost_dir, 'tmp-unset')], { ...BASE_ENV, TMPDIR: fake_tmp, ...channel_env });
  const wrong_run = run(check_layers, [layer_page, path.join(lost_dir, 'tmp-wrong')], { ...BASE_ENV, TMPDIR: fake_tmp, FIGURE_PLAYWRIGHT_DIR: bogus_dir, ...channel_env });
  const wrong_text = wrong_run.stdout + wrong_run.stderr;
  check('没设 FIGURE_PLAYWRIGHT_DIR 时找得到系统临时目录下的 figure-playwright', unset_run.status === 0, lastLine(unset_run));
  const ok = check(
    'FIGURE_PLAYWRIGHT_DIR 指向没装的目录时不找系统临时目录：报错、退出码 2，说明设了变量就不找',
    wrong_run.status === 2 && wrong_text.includes(bogus_dir) && wrong_text.includes('设了 FIGURE_PLAYWRIGHT_DIR 时不找系统临时目录'),
    `退出码 ${wrong_run.status}`,
  );
  if (ok) expectDiff(1, 'FIGURE_PLAYWRIGHT_DIR 设了却指错时报错，不退回系统临时目录去找（与旧的 gen-composition.mjs、gen_gantt.mjs 一样）');
}

// ---------- 八、技能目录里的文字 ----------

console.log('\n八、技能目录里的文字');
{
  const text_list = walk(SKILL)
    .filter((file) => /\.(md|mjs|json|html)$/.test(file))
    .map((file) => ({ file: path.relative(REPO, file), text: fs.readFileSync(file, 'utf8') }));
  const hitsOf = (pattern, filter = () => true) => text_list.filter(({ file, text }) => filter(file) && pattern.test(text)).map(({ file }) => file);
  const docOnly = (file) => file.endsWith('SKILL.md') || file.includes('/references/');
  let hit_list = hitsOf(/工作台/);
  check('没有“工作台”', !hit_list.length, hit_list.join('、'));
  hit_list = hitsOf(/(LAYER|SHOT)_(PLAYWRIGHT|BROWSER)/);
  check('没有旧的环境变量 LAYER_PLAYWRIGHT_DIR、LAYER_BROWSER_CHANNEL、SHOT_PLAYWRIGHT_DIR、SHOT_BROWSER_CHANNEL', !hit_list.length, hit_list.join('、'));
  hit_list = hitsOf(/subsystem-design|bid-technical-proposal|user-manual\/|software-project-docs/);
  check('没有旧技能名和旧路径', !hit_list.length, hit_list.join('、'));
  // 压平脚本把层次框图的导出模式记作 'layer-diagram'，这是模式名，只打印在控制台
  const layer_name_list = text_list.flatMap(({ file, text }) => (text.match(/[^\n]*layer-diagram[^\n]*/g) || []).filter((line) => !/'layer-diagram'/.test(line)).map(() => file));
  check('“layer-diagram”只作压平脚本里的模式名', !layer_name_list.length, layer_name_list.join('、'));
  hit_list = hitsOf(/mermaid/i, docOnly);
  check('SKILL.md 与 references 里没有 Mermaid', !hit_list.length, hit_list.join('、'));
  hit_list = hitsOf(/(^|[^a-z])ref\//, docOnly);
  check('SKILL.md 与 references 里没有 ref/', !hit_list.length, hit_list.join('、'));
  expectDiff(6, '脚本的文件头、注释与报错里的路径、技能名改成 doc-figures 里的位置（不影响输出）');
}

// ---------- 九、规定文件里的定义例子 ----------

console.log('\n九、规定文件里的定义例子');
{
  const doc_dir = path.join(IN_ROOT, 'doc-examples');
  const uml_dir = path.join(doc_dir, 'uml');
  fs.mkdirSync(uml_dir, { recursive: true });
  const composition_list = [];
  for (const file of walk(path.join(SKILL, 'references')).filter((name) => name.endsWith('.md'))) {
    const block_list = [...fs.readFileSync(file, 'utf8').matchAll(/```json\n([\s\S]*?)\n```/g)].map((match) => match[1]);
    block_list.forEach((block, index) => {
      const name = `${path.basename(file, '.md')}-${index + 1}.json`;
      let definition;
      try {
        definition = JSON.parse(block);
      } catch (error) {
        check(`${path.relative(SKILL, file)} 第 ${index + 1} 段 JSON 能解析`, false, error.message);
        return;
      }
      if (definition.type) fs.writeFileSync(path.join(uml_dir, name), block);
      else if (definition.root) composition_list.push({ name, block });
    });
  }
  const out_dir = path.join(NEW_ROOT, 'doc-examples');
  const gen = run(path.join(NEW, 'gen-figure.mjs'), [uml_dir, out_dir], NEW_ENV);
  check('UML 定义例子都能生成', gen.status === 0, `${fs.readdirSync(uml_dir).length} 个，${lastLine(gen)}`);
  const render = run(path.join(NEW, 'render-figures.mjs'), [out_dir], NEW_ENV);
  check('UML 定义例子自检没有问题', render.status === 0, lastLine(render));
  for (const { name, block } of composition_list) {
    const json_path = path.join(doc_dir, name);
    fs.writeFileSync(json_path, block);
    const composition_run = run(path.join(NEW, 'gen-composition.mjs'), [json_path, path.join(out_dir, name.replace(/\.json$/, '.html'))], NEW_ENV);
    check(`组成图定义例子 ${name} 能生成、自检没有告警`, composition_run.status === 0, lastLine(composition_run));
  }
}

// ---------- 汇总 ----------

const fail_list = result_list.filter(({ ok }) => !ok);
console.log('\n与旧脚本的差别，按改动归类：');
for (const change of [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]) {
  for (const { what } of diff_list.filter((item) => item.change === change)) console.log(`  改动 ${change}：${what}`);
}
console.log(`样例：${Object.keys(CHANGED_SAMPLE_MAP).length} 个 UML 样例照规定改过内容，查的是能生成、自检没有问题：${Object.keys(CHANGED_SAMPLE_MAP).join('、')}`);
console.log(`PNG（逐字节比）：${png_stat.bytes} 张逐字节相同，${png_stat.differ} 张字节不同${png_size_only ? '（用了 --png-size-only，字节不同的只比了尺寸）' : ''}`);
console.log(`对照图 sheet-N.png（只比尺寸，不比字节）：${png_stat.sheet} 张`);
console.log(`共 ${result_list.length} 项，通过 ${result_list.length - fail_list.length} 项，不通过 ${fail_list.length} 项`);
for (const { name, note } of fail_list) console.log(`  不通过：${name}${note ? `：${note}` : ''}`);
if (keep) console.log(`输出留在 ${WORK}`);
else fs.rmSync(WORK, { recursive: true, force: true });
process.exit(fail_list.length ? 1 : 0);
