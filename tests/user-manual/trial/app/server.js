'use strict';
// 图书角借还登记。只用 Node 自带的模块；数据放在内存里，启动时从数据文件读入，不写回文件。
const http = require('http');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const PORT = Number(process.env.PORT) || 3200;
const DATA_FILE = path.resolve(process.env.DATA_FILE || path.join(__dirname, 'data.json'));
const COOKIE = `sid${PORT}`;
const CSS = fs.readFileSync(path.join(__dirname, 'style.css'));
const CATEGORIES = ['业务', '管理', '文学', '生活'];
const NAV = {
  成员: [['/', '首页'], ['/books', '找书'], ['/records', '借阅记录']],
  管理员: [['/', '首页'], ['/books', '找书'], ['/records', '借阅记录'], ['/manage', '图书管理'], ['/rules', '借阅规则']],
};

let db;
const sessions = new Map(); // 会话号 → { userId, flash }

// ---------- 数据 ----------

const pad = (n) => String(n).padStart(2, '0');
const ymd = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const today = () => ymd(new Date());
const utc = (text) => { const [y, m, d] = text.split('-').map(Number); return Date.UTC(y, m - 1, d); };
const daysBetween = (from, to) => Math.round((utc(to) - utc(from)) / 864e5);

// 把“2026-12-14”平移若干天
function shift(text, days) {
  const [y, m, d] = text.split('-').map(Number);
  return ymd(new Date(y, m - 1, d + days));
}

function load() {
  const data = JSON.parse(fs.readFileSync(DATA_FILE, 'utf8'));
  // 数据文件以 asOf 为当天写成，启动时整体平移到今天
  const days = daysBetween(data.asOf, today());
  for (const l of data.loans) {
    for (const k of ['out', 'due', 'back']) if (l[k]) l[k] = shift(l[k], days);
  }
  db = data;
}

const userOf = (id) => db.users.find((u) => u.id === id);
const bookOf = (id) => db.books.find((b) => String(b.id) === String(id));
const loanOf = (id) => db.loans.find((l) => String(l.id) === String(id));
const nextId = (list) => Math.max(0, ...list.map((x) => x.id)) + 1;
const onLoan = (bookId) => db.loans.find((l) => l.book === bookId && !l.back);
const holding = (userId) => db.loans.filter((l) => l.user === userId && !l.back).length;
const lateDays = (l) => (l.back ? 0 : Math.max(0, daysBetween(l.due, today())));
const stateOf = (l) => (l.back ? '已归还' : lateDays(l) ? '已逾期' : '借阅中');
const field = (f, name) => (f.get(name) || '').trim();

// ---------- 页面片段 ----------

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const notice = (f) => (f ? `<div class="flash${f.error ? ' error' : ''}">${esc(f.text)}</div>` : '');
const options = (values, chosen, labels = values) => values
  .map((v, i) => `<option value="${esc(v)}"${String(v) === String(chosen) ? ' selected' : ''}>${esc(labels[i])}</option>`).join('');
const postButton = (action, id, label, cls) =>
  `<form class="inline" method="post" action="${action}"><input type="hidden" name="id" value="${id}"><button class="${cls}">${label}</button></form>`;
const infoTable = (pairs) => `<table class="info">${pairs.map(([k, v]) => `<tr><th>${k}</th><td>${v}</td></tr>`).join('')}</table>`;

function table(heads, rows, empty) {
  if (!rows.length) return `<p class="empty">${empty}</p>`;
  return `<table><thead><tr>${heads.map((h) => `<th>${h}</th>`).join('')}</tr></thead><tbody>`
    + rows.map((cells) => `<tr${cells.late ? ' class="late"' : ''}>${cells.map((c) => `<td>${c}</td>`).join('')}</tr>`).join('')
    + '</tbody></table>';
}

function html(title, body, bodyClass = '') {
  return `<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><title>${esc(title)}</title>`
    + `<link rel="stylesheet" href="/style.css"></head><body${bodyClass ? ` class="${bodyClass}"` : ''}>${body}</body></html>`;
}

function page(ctx, title, body, current) {
  const u = ctx.user;
  const nav = NAV[u.role].map(([href, name]) => `<a href="${href}"${href === current ? ' class="on"' : ''}>${name}</a>`).join('');
  return html(`${title} - 图书角借还登记`,
    `<header class="top"><span class="brand">图书角借还登记</span>`
    + `<span class="who">${esc(u.name)}（${u.role}）<a href="/logout">退出</a></span></header>`
    + `<div class="frame"><nav class="side">${nav}</nav>`
    + `<main class="work"><h1>${esc(title)}</h1>${notice(ctx.flash)}${body}</main></div>`);
}

function loginPage(error) {
  const group = (role) => `<optgroup label="${role}">` + db.users.filter((u) => u.role === role)
    .map((u) => `<option value="${u.id}">${esc(u.name)}</option>`).join('') + '</optgroup>';
  return html('登录 - 图书角借还登记',
    `<form class="login" method="post" action="/login"><h1>图书角借还登记</h1>${notice(error && { text: error, error: true })}`
    + `<div class="field"><label>账号</label><select name="user"><option value="">请选择账号</option>${group('管理员')}${group('成员')}</select></div>`
    + '<button class="btn wide">登录</button></form>', 'login-page');
}

// ---------- 各页面 ----------

const R = {}; // “方法 路径” → [能用的角色, 处理函数]
const BOTH = ['成员', '管理员'];
const ADMIN = ['管理员'];

R['GET /'] = [BOTH, (ctx) => {
  const cards = [['/books', '找书', '按书名或作者找书，看书在不在架上，在架的可以直接借。'],
    ['/records', '借阅记录', ctx.user.role === '管理员' ? '查看全部借阅记录，登记还书。' : '查看本人借过的书，登记还书。']];
  if (ctx.user.role === '管理员') cards.push(['/manage', '图书管理', '新增图书，修改图书信息。'], ['/rules', '借阅规则', '设置借期和每人同时借阅的上限。']);
  return page(ctx, '首页', `<p>${esc(ctx.user.name)}，您好！请选择要办理的事项。</p><div class="cards">`
    + cards.map(([href, name, text]) => `<a class="card" href="${href}"><b>${name}</b><span>${text}</span></a>`).join('') + '</div>', '/');
}];

R['GET /books'] = [BOTH, (ctx, q) => {
  const word = field(q, 'q');
  const category = CATEGORIES.includes(q.get('category')) ? q.get('category') : '';
  const rows = db.books.filter((b) => (!word || b.title.includes(word) || b.author.includes(word)) && (!category || b.category === category))
    .map((b) => {
      const l = onLoan(b.id);
      return [esc(b.title), esc(b.author), b.category, esc(b.place),
        l ? `已借出（${esc(userOf(l.user).name)}，${l.due} 应还）` : '<span class="tag in">在架</span>',
        l ? '' : `<a class="btn small" href="/borrow?book=${b.id}">借书</a>`];
    });
  const bar = '<form class="toolbar" method="get" action="/books">'
    + `<input type="text" name="q" value="${esc(word)}" placeholder="书名或作者">`
    + `<select name="category">${options(['', ...CATEGORIES], category, ['全部类别', ...CATEGORIES])}</select>`
    + '<button class="btn light">查询</button></form>';
  return page(ctx, '找书', bar + table(['书名', '作者', '类别', '存放位置', '状态', '操作'], rows, '没有找到符合条件的图书。'), '/books');
}];

function borrowPage(ctx, b) {
  const t = today();
  const held = holding(ctx.user.id);
  const reason = onLoan(b.id) ? '这本书已经借出，暂时不能借。'
    : held >= db.rules.limit ? `您手上已有 ${held} 本书未还，达到了每人同时借阅的上限（${db.rules.limit} 本），请先还书再借。` : '';
  if (reason) ctx.flash = { text: reason, error: true };
  const confirm = reason ? '' : `<form class="inline" method="post" action="/borrow"><input type="hidden" name="book" value="${b.id}"><button class="btn">确认借书</button></form>`;
  return page(ctx, '借书登记', infoTable([['书名', esc(b.title)], ['作者', esc(b.author)], ['存放位置', esc(b.place)],
    ['借阅人', esc(ctx.user.name)], ['借出日期', t], ['应还日期', `${shift(t, db.rules.days)}（借期 ${db.rules.days} 天）`]])
    + `<div class="actions">${confirm}<a class="btn light" href="/books">返回</a></div>`, '/books');
}

R['GET /borrow'] = [BOTH, (ctx, q, res) => {
  const b = bookOf(q.get('book'));
  return b ? borrowPage(ctx, b) : missing(ctx, res, '没有找到这本书。');
}];

R['POST /borrow'] = [BOTH, (ctx, f, res) => {
  const b = bookOf(f.get('book'));
  if (!b) return missing(ctx, res, '没有找到这本书。');
  if (onLoan(b.id) || holding(ctx.user.id) >= db.rules.limit) return borrowPage(ctx, b);
  const t = today();
  const l = { id: nextId(db.loans), book: b.id, user: ctx.user.id, out: t, due: shift(t, db.rules.days), back: null, renewed: false };
  db.loans.push(l);
  return go(ctx, res, '/records', `已登记借出《${b.title}》，请在 ${l.due} 前归还。`);
}];

function filterLoans(userId, status) {
  return db.loans.filter((l) => (!userId || l.user === userId)
      && (!status || (status === '已归还') === Boolean(l.back)))
    .sort((a, b) => b.out.localeCompare(a.out) || b.id - a.id);
}

R['GET /records'] = [BOTH, (ctx, q) => {
  const admin = ctx.user.role === '管理员';
  const who = admin ? (userOf(q.get('user')) ? q.get('user') : '') : ctx.user.id;
  const status = admin && ['未归还', '已归还'].includes(q.get('status')) ? q.get('status') : '';
  const rows = filterLoans(who, status).map((l) => {
    const state = stateOf(l);
    const ops = l.user === ctx.user.id && !l.back ? [`<a href="/return?loan=${l.id}">还书</a>`,
      !l.renewed && state === '借阅中' ? postButton('/renew', l.id, '续借', 'link') : ''].join(' ') : '';
    const cells = [esc(bookOf(l.book).title), ...(admin ? [esc(userOf(l.user).name)] : []), l.out,
      l.due + (l.renewed ? '（已续借）' : ''), l.back || '',
      state === '已逾期' ? `<span class="tag late">已逾期 ${lateDays(l)} 天</span>` : `<span class="tag${l.back ? '' : ' in'}">${state}</span>`, ops];
    cells.late = state === '已逾期';
    return cells;
  });
  let bar = '';
  if (admin) {
    const people = db.users;
    const query = new URLSearchParams({ user: who, status }).toString();
    bar = '<form class="toolbar" method="get" action="/records">'
      + `<label>借阅人</label><select name="user">${options(['', ...people.map((u) => u.id)], who, ['全部', ...people.map((u) => u.name)])}</select>`
      + `<label>是否归还</label><select name="status">${options(['', '未归还', '已归还'], status, ['全部', '未归还', '已归还'])}</select>`
      + `<button class="btn light">查询</button><a class="btn light" href="/records/export?${query}">导出</a></form>`;
  }
  const heads = ['书名', ...(admin ? ['借阅人'] : []), '借出日期', '应还日期', '归还日期', '状态', '操作'];
  return page(ctx, '借阅记录', bar + table(heads, rows, '没有符合条件的借阅记录。'), '/records');
}];

R['GET /records/export'] = [ADMIN, (ctx, q, res) => {
  const who = userOf(q.get('user')) ? q.get('user') : '';
  const status = ['未归还', '已归还'].includes(q.get('status')) ? q.get('status') : '';
  const cell = (v) => (/[",\r\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v);
  const lines = [['书名', '作者', '借阅人', '借出日期', '应还日期', '归还日期', '状态'], ...filterLoans(who, status).map((l) => {
    const b = bookOf(l.book);
    return [b.title, b.author, userOf(l.user).name, l.out, l.due, l.back || '', stateOf(l)];
  })].map((r) => r.map(cell).join(','));
  const name = new TextDecoder('gbk').decode(Buffer.from(`借阅记录-${today()}.csv`));
  send(res, 200, `﻿${lines.join('\r\n')}\r\n`, 'text/csv; charset=utf-8',
    { 'Content-Disposition': `attachment; filename*=UTF-8''${encodeURIComponent(name)}` });
}];

function ownOpenLoan(ctx, id) {
  const l = loanOf(id);
  return l && l.user === ctx.user.id && !l.back ? l : null;
}

R['GET /return'] = [BOTH, (ctx, q, res) => {
  const l = ownOpenLoan(ctx, q.get('loan'));
  if (!l) return missing(ctx, res, '没有找到这条未还的借阅记录。');
  const b = bookOf(l.book);
  if (lateDays(l)) ctx.flash = { text: `这本书已过应还日期 ${lateDays(l)} 天，请尽快放回书架后登记。`, error: true };
  return page(ctx, '还书登记', infoTable([['书名', esc(b.title)], ['存放位置', esc(b.place)], ['借阅人', esc(ctx.user.name)],
    ['借出日期', l.out], ['应还日期', l.due], ['归还日期', today()]])
    + '<p class="hint">请先把书放回原来的书架位置，再单击“确认还书”。</p>'
    + `<div class="actions">${postButton('/return', l.id, '确认还书', 'btn')}<a class="btn light" href="/records">返回</a></div>`, '/records');
}];

R['POST /return'] = [BOTH, (ctx, f, res) => {
  const l = ownOpenLoan(ctx, f.get('id'));
  if (!l) return go(ctx, res, '/records', '这条借阅记录不能还书。', true);
  l.back = today();
  return go(ctx, res, '/records', `已登记归还《${bookOf(l.book).title}》，谢谢！`);
}];

R['POST /renew'] = [BOTH, (ctx, f, res) => {
  const l = ownOpenLoan(ctx, f.get('id'));
  if (!l || l.renewed || lateDays(l)) return go(ctx, res, '/records', '这条借阅记录不能续借：每本书只能续借一次，过了应还日期也不能续借。', true);
  Object.assign(l, { due: shift(l.due, db.rules.days), renewed: true });
  return go(ctx, res, '/records', `已续借《${bookOf(l.book).title}》，应还日期改为 ${l.due}。`);
}];

R['GET /manage'] = [ADMIN, (ctx) => {
  const rows = db.books.map((b) => [esc(b.title), esc(b.author), b.category, esc(b.place), onLoan(b.id) ? '已借出' : '在架',
    `<a href="/manage/edit?id=${b.id}">修改</a>`]);
  return page(ctx, '图书管理', `<div class="toolbar"><a class="btn" href="/manage/edit">新增图书</a><span class="hint">共 ${db.books.length} 本</span></div>`
    + table(['书名', '作者', '类别', '存放位置', '状态', '操作'], rows, '还没有图书。'), '/manage');
}];

function editPage(ctx, v, error) {
  if (error) ctx.flash = { text: error, error: true };
  return page(ctx, v.id ? '修改图书' : '新增图书', '<form method="post" action="/manage/edit">'
    + `<input type="hidden" name="id" value="${v.id || ''}">`
    + `<div class="field"><label>书名</label><input type="text" name="title" value="${esc(v.title)}"></div>`
    + `<div class="field"><label>作者</label><input type="text" name="author" value="${esc(v.author)}"></div>`
    + `<div class="field"><label>类别</label><select name="category">${options(['', ...CATEGORIES], v.category, ['请选择类别', ...CATEGORIES])}</select></div>`
    + `<div class="field"><label>存放位置</label><input type="text" name="place" value="${esc(v.place)}" placeholder="如：1 号架 2 层"></div>`
    + '<div class="actions"><button class="btn">保存</button><a class="btn light" href="/manage">返回</a></div></form>', '/manage');
}

R['GET /manage/edit'] = [ADMIN, (ctx, q, res) => {
  if (!q.get('id')) return editPage(ctx, {});
  const b = bookOf(q.get('id'));
  return b ? editPage(ctx, b) : missing(ctx, res, '没有找到这本书。');
}];

R['POST /manage/edit'] = [ADMIN, (ctx, f, res) => {
  const v = { id: Number(f.get('id')) || 0, title: field(f, 'title'), author: field(f, 'author'), category: f.get('category'), place: field(f, 'place') };
  const error = !v.title ? '请填写书名。' : !v.author ? '请填写作者。' : !CATEGORIES.includes(v.category) ? '请选择类别。' : !v.place ? '请填写存放位置。' : '';
  if (error) return editPage(ctx, v, error);
  if (v.id) {
    const b = bookOf(v.id);
    if (!b) return missing(ctx, res, '没有找到这本书。');
    Object.assign(b, { title: v.title, author: v.author, category: v.category, place: v.place });
    return go(ctx, res, '/manage', `已保存《${b.title}》的修改。`);
  }
  db.books.push({ ...v, id: nextId(db.books) });
  return go(ctx, res, '/manage', `已新增《${v.title}》。`);
}];

function rulesPage(ctx, v, error) {
  if (error) ctx.flash = { text: error, error: true };
  return page(ctx, '借阅规则', '<form method="post" action="/rules">'
    + `<div class="field"><label>借期（天）</label><input type="number" name="days" min="7" max="90" value="${esc(v.days)}"></div>`
    + `<div class="field"><label>每人同时借阅上限（本）</label><input type="number" name="limit" min="1" max="10" value="${esc(v.limit)}"></div>`
    + '<p class="hint">修改后只对之后的借书登记生效，已经借出的书应还日期不变。</p>'
    + '<button class="btn">保存</button></form>', '/rules');
}

R['GET /rules'] = [ADMIN, (ctx) => rulesPage(ctx, db.rules)];

R['POST /rules'] = [ADMIN, (ctx, f, res) => {
  const v = { days: field(f, 'days'), limit: field(f, 'limit') };
  const days = Number(v.days);
  const limit = Number(v.limit);
  if (!Number.isInteger(days) || days < 7 || days > 90) return rulesPage(ctx, v, '借期请填 7 到 90 之间的整数。');
  if (!Number.isInteger(limit) || limit < 1 || limit > 10) return rulesPage(ctx, v, '借阅上限请填 1 到 10 之间的整数。');
  db.rules = { days, limit };
  return go(ctx, res, '/rules', '借阅规则已保存。');
}];

// ---------- 请求处理 ----------

function send(res, code, body, type = 'text/html; charset=utf-8', headers = {}) {
  res.writeHead(code, { 'Content-Type': type, 'Cache-Control': 'no-store', ...headers });
  res.end(body);
}

function redirect(res, to, cookie) {
  const headers = { Location: to.replace(/[^\x21-\x7e]/g, encodeURIComponent) };
  if (cookie) headers['Set-Cookie'] = cookie;
  res.writeHead(303, headers);
  res.end();
}

function go(ctx, res, to, text, error = false) {
  ctx.session.flash = { text, error };
  redirect(res, to);
}

function missing(ctx, res, text) {
  send(res, 404, page(ctx, '页面不存在', `<p>${esc(text)}</p><p class="back"><a href="/">返回首页</a></p>`));
}

function readForm(req) {
  return new Promise((resolve, reject) => {
    let body = '';
    req.setEncoding('utf8');
    req.on('data', (chunk) => { body += chunk; if (body.length > 1e5) req.destroy(); });
    req.on('end', () => resolve(new URLSearchParams(body)));
    req.on('error', reject);
  });
}

async function handle(req, res) {
  const url = new URL(req.url, 'http://localhost');
  const p = url.pathname;
  const params = req.method === 'POST' ? await readForm(req) : url.searchParams;
  if (p === '/style.css') return send(res, 200, CSS, 'text/css; charset=utf-8');
  if (p === '/favicon.ico') return send(res, 204, '');
  if (p === '/reset' && req.method === 'POST') {
    load();
    return send(res, 200, '数据已恢复到初始状态。\n', 'text/plain; charset=utf-8');
  }
  if (p === '/login') {
    if (req.method !== 'POST') return send(res, 200, loginPage());
    const u = userOf(params.get('user'));
    if (!u) return send(res, 200, loginPage('请选择账号。'));
    const sid = crypto.randomBytes(16).toString('hex');
    sessions.set(sid, { userId: u.id });
    return redirect(res, '/', `${COOKIE}=${sid}; Path=/; HttpOnly; SameSite=Lax`);
  }
  const sid = (req.headers.cookie || '').split(';').map((s) => s.trim()).find((s) => s.startsWith(`${COOKIE}=`))?.slice(COOKIE.length + 1);
  const session = sid && sessions.get(sid);
  const user = session && userOf(session.userId);
  if (!user) return redirect(res, '/login');
  if (p === '/logout') {
    sessions.delete(sid);
    return redirect(res, '/login', `${COOKIE}=; Path=/; Max-Age=0`);
  }
  const ctx = { user, session, flash: session.flash };
  delete session.flash;
  const route = R[`${req.method} ${p}`];
  if (!route || !route[0].includes(user.role)) return missing(ctx, res, '没有找到这个页面。');
  const out = route[1](ctx, params, res);
  if (typeof out === 'string') send(res, 200, out);
}

const server = http.createServer((req, res) => {
  handle(req, res).catch((err) => {
    console.error(err);
    if (!res.headersSent) {
      send(res, 500, html('出错了 - 图书角借还登记', '<div class="lone"><h1>出错了</h1><p>系统暂时无法处理这个请求，请稍后再试。</p><p><a href="/">返回首页</a></p></div>'));
    }
  });
});

server.on('error', (err) => {
  console.error(err.code === 'EADDRINUSE' ? `端口 ${PORT} 已被占用，请用环境变量 PORT 换一个端口。` : err.message);
  process.exit(1);
});

load();
server.listen(PORT, '127.0.0.1', () => {
  console.log(`图书角借还登记已启动：http://127.0.0.1:${PORT}/ ，数据文件：${DATA_FILE}`);
});
