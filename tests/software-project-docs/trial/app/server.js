'use strict';
// 设备报修系统。只用 Node 自带的模块；数据放在内存里，启动时从数据文件读入，不写回文件。
const http = require('http');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const PORT = Number(process.env.PORT) || 3100;
const DATA_FILE = path.resolve(process.env.DATA_FILE || path.join(__dirname, 'data.json'));
const COOKIE = `sid${PORT}`;
const CSS = fs.readFileSync(path.join(__dirname, 'style.css'));
const NAV = {
  报修人: [['/', '首页'], ['/new', '我要报修'], ['/mine', '报修查询']],
  维修员: [['/', '首页'], ['/pending', '报修受理'], ['/tasks', '维修登记']],
};
const STATUS_CLASS = { 待受理: 'wait', 维修中: 'doing', 已完成: 'done' };

let db;
const sessions = new Map(); // 会话号 → { userId, flash }

// ---------- 数据 ----------

const pad = (n) => String(n).padStart(2, '0');
const ymd = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const now = () => {
  const d = new Date();
  return `${ymd(d)} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
};

// 把“2026-12-14 09:12”或“2026-12-14”平移若干天
function shift(text, days) {
  const m = /^(\d{4})-(\d{2})-(\d{2})(.*)$/.exec(text);
  return ymd(new Date(+m[1], +m[2] - 1, +m[3] + days)) + m[4];
}

function load() {
  const data = JSON.parse(fs.readFileSync(DATA_FILE, 'utf8'));
  // 数据文件以 asOf 为当天写成，启动时整体平移到今天
  const [y, m, d] = data.asOf.split('-').map(Number);
  const t = new Date();
  const days = Math.round((Date.UTC(t.getFullYear(), t.getMonth(), t.getDate()) - Date.UTC(y, m - 1, d)) / 864e5);
  data.reports.sort((a, b) => a.time.localeCompare(b.time));
  for (const r of data.reports) {
    r.time = shift(r.time, days);
    r.log.forEach((e) => { e.time = shift(e.time, days); });
    r.no = null;
  }
  db = data;
  db.reports.forEach((r) => { r.no = makeNo(r.time); });
}

// 报修单号：报修日期加当天的三位顺序号
function makeNo(time) {
  const day = time.slice(0, 10);
  const n = db.reports.filter((r) => r.no && r.time.startsWith(day)).length + 1;
  return day.replace(/-/g, '') + String(n).padStart(3, '0');
}

const userOf = (id) => db.users.find((u) => u.id === id);
const deviceOf = (code) => db.devices.find((d) => d.code === code);
const reportOf = (id) => db.reports.find((r) => String(r.id) === String(id));
const field = (f, name) => (f.get(name) || '').trim();

// ---------- 页面片段 ----------

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const notice = (f) => (f ? `<div class="flash${f.error ? ' error' : ''}">${esc(f.text)}</div>` : '');
const tag = (status) => `<span class="tag ${STATUS_CLASS[status] || ''}">${status}</span>`;
const urgent = (v) => (v === '紧急' ? '<span class="tag urgent">紧急</span>' : '一般');
const deviceText = (r) => `${r.device} ${esc(deviceOf(r.device).name)}`;
const when = (time) => time.replace(' ', '&nbsp;'); // 表格里日期和时间不折行
const urged = (r) => (r.urges ? `已催办&nbsp;${r.urges}&nbsp;次` : '');
const link = (r, text, hash = '') => `<a href="/report?id=${r.id}${hash}">${text}</a>`;
const radios = (name, values, checked) => values
  .map((v) => `<label class="opt"><input type="radio" name="${name}" value="${v}"${v === checked ? ' checked' : ''}>${v}</label>`).join('');
const postButton = (action, id, label, cls = 'btn small') =>
  `<form class="inline" method="post" action="${action}"><input type="hidden" name="id" value="${id}"><button class="${cls}">${label}</button></form>`;
const infoTable = (pairs) => `<table class="info">${pairs.map(([k, v]) => `<tr><th>${k}</th><td>${v}</td></tr>`).join('')}</table>`;

function table(heads, rows, empty) {
  if (!rows.length) return `<p class="empty">${empty}</p>`;
  return `<table><thead><tr>${heads.map((h) => `<th>${h}</th>`).join('')}</tr></thead><tbody>`
    + rows.map((cells) => `<tr>${cells.map((c) => `<td>${c}</td>`).join('')}</tr>`).join('') + '</tbody></table>';
}

function html(title, body, bodyClass = '') {
  return `<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><title>${esc(title)}</title>`
    + `<link rel="stylesheet" href="/style.css"></head><body${bodyClass ? ` class="${bodyClass}"` : ''}>${body}</body></html>`;
}

function page(ctx, title, body, current) {
  const u = ctx.user;
  const nav = NAV[u.role].map(([href, name]) => `<a href="${href}"${href === current ? ' class="on"' : ''}>${name}</a>`).join('');
  return html(`${title} - 设备报修系统`,
    `<header class="top"><span class="brand">设备报修系统</span>`
    + `<span class="who">${esc(u.name)}（${esc(u.dept)}，${u.role}）<a href="/logout">退出</a></span></header>`
    + `<div class="frame"><nav class="side">${nav}</nav>`
    + `<main class="work"><h1>${esc(title)}</h1>${notice(ctx.flash)}${body}</main></div>`);
}

function loginPage(error) {
  const group = (role) => `<optgroup label="${role}">` + db.users.filter((u) => u.role === role)
    .map((u) => `<option value="${u.id}">${esc(u.name)}（${esc(u.dept)}）</option>`).join('') + '</optgroup>';
  return html('登录 - 设备报修系统',
    `<form class="login" method="post" action="/login"><h1>设备报修系统</h1>${notice(error && { text: error, error: true })}`
    + `<div class="field"><label>账号</label><select name="user"><option value="">请选择账号</option>${group('报修人')}${group('维修员')}</select></div>`
    + '<button class="btn wide">登录</button></form>', 'login-page');
}

// ---------- 各页面 ----------

const R = {}; // “方法 路径” → [能用的角色, 处理函数]
const BOTH = ['报修人', '维修员'];

R['GET /'] = [BOTH, (ctx) => {
  const cards = ctx.user.role === '报修人'
    ? [['/new', '我要报修', '办公设备出了故障，在这里填写报修单。'], ['/mine', '报修查询', '查看本人报修单的进度和处理记录，维修完成后评价。']]
    : [['/pending', '报修受理', '查看待受理的报修单，受理后由本人负责维修。'], ['/tasks', '维修登记', '查看本人受理的报修单，登记维修情况。']];
  return page(ctx, '首页', `<p>${esc(ctx.user.name)}，您好！请选择要办理的事项。</p><div class="cards">`
    + cards.map(([href, name, text]) => `<a class="card" href="${href}"><b>${name}</b><span>${text}</span></a>`).join('') + '</div>', '/');
}];

function newForm(ctx, v = {}, error) {
  const options = db.devices.map((d) => `<option value="${d.code}"${v.device === d.code ? ' selected' : ''}>${d.code} ${esc(d.name)}（${esc(d.place)}）</option>`).join('');
  if (error) ctx.flash = { text: error, error: true };
  return page(ctx, '我要报修', '<form method="post" action="/new">'
    + `<div class="field"><label>故障设备</label><select name="device"><option value="">请选择设备</option>${options}</select></div>`
    + `<div class="field"><label>故障现象</label><textarea name="symptom" maxlength="200" placeholder="请写明设备出现了什么问题">${esc(v.symptom)}</textarea></div>`
    + `<div class="field"><label>紧急程度</label>${radios('urgency', ['一般', '紧急'], v.urgency === '紧急' ? '紧急' : '一般')}`
    + '<div class="hint">影响多人办公的，如会议室的投影仪、整层共用的打印机，请选“紧急”。</div></div>'
    + `<div class="field"><label>联系电话</label><input type="text" name="phone" value="${esc(v.phone ?? ctx.user.phone)}"></div>`
    + '<button class="btn">提交报修</button></form>', '/new');
}

R['GET /new'] = [['报修人'], (ctx) => newForm(ctx)];

R['POST /new'] = [['报修人'], (ctx, f, res) => {
  const v = { device: f.get('device'), symptom: field(f, 'symptom'), urgency: f.get('urgency'), phone: field(f, 'phone') };
  const error = !deviceOf(v.device) ? '请选择故障设备。' : !v.symptom ? '请填写故障现象。' : !v.phone ? '请填写联系电话。' : '';
  if (error) return newForm(ctx, v, error);
  const time = now();
  const r = {
    id: Math.max(0, ...db.reports.map((x) => x.id)) + 1, time, reporter: ctx.user.id, device: v.device, symptom: v.symptom,
    urgency: v.urgency === '紧急' ? '紧急' : '一般', phone: v.phone, status: '待受理', urges: 0,
    log: [{ time, who: ctx.user.id, text: '提交报修' }],
  };
  r.no = makeNo(time);
  db.reports.push(r);
  return go(ctx, res, '/mine', `报修已提交，报修单号 ${r.no}。`);
}];

R['GET /mine'] = [['报修人'], (ctx, q) => {
  const status = STATUS_CLASS[q.get('status')] ? q.get('status') : '';
  const rows = db.reports.filter((r) => r.reporter === ctx.user.id && (!status || r.status === status))
    .sort((a, b) => b.time.localeCompare(a.time))
    .map((r) => [link(r, r.no), deviceText(r), esc(r.symptom), when(r.time), tag(r.status), [
      link(r, '查看'),
      r.status !== '已完成' ? postButton('/urge', r.id, '催办', 'link') : '',
      r.status === '已完成' && !r.rating ? link(r, '评价', '#rate') : '',
    ].join(' ')]);
  const filter = '<form class="toolbar" method="get" action="/mine"><label>状态</label><select name="status">'
    + ['', '待受理', '维修中', '已完成'].map((v) => `<option value="${v}"${v === status ? ' selected' : ''}>${v || '全部'}</option>`).join('')
    + '</select><button class="btn light">查询</button></form>';
  return page(ctx, '报修查询', filter + table(['报修单号', '设备', '故障现象', '报修时间', '状态', '操作'], rows, '没有符合条件的报修单。'), '/mine');
}];

function detail(ctx, r, error, v = {}) {
  const u = ctx.user;
  const d = deviceOf(r.device);
  const reporter = userOf(r.reporter);
  const handler = r.handler && userOf(r.handler);
  let body = infoTable([
    ['报修单号', r.no], ['故障设备', `${d.code} ${esc(d.name)}`], ['存放位置', esc(d.place)], ['故障现象', esc(r.symptom)],
    ['紧急程度', urgent(r.urgency)], ['报修人', `${esc(reporter.name)}（${esc(reporter.dept)}）`], ['联系电话', esc(r.phone)],
    ['报修时间', r.time], ['状态', tag(r.status)], ['维修员', handler ? esc(handler.name) : '尚未受理'],
  ]);
  const actions = [];
  if (u.role === '报修人' && r.status !== '已完成') actions.push(postButton('/urge', r.id, '催办', 'btn light'));
  if (u.role === '维修员' && r.status === '待受理') actions.push(postButton('/accept', r.id, '受理', 'btn'));
  if (actions.length) body += `<div class="actions">${actions.join('')}</div>`;
  if (r.result) body += '<h2>维修情况</h2>' + infoTable([['故障原因', esc(r.cause)], ['处理措施', esc(r.measure)], ['处理结果', r.result]]);
  if (u.role === '维修员' && r.handler === u.id && r.status === '维修中') {
    body += `<h2 id="record">维修登记</h2><form method="post" action="/record"><input type="hidden" name="id" value="${r.id}">`
      + `<div class="field"><label>故障原因</label><input type="text" name="cause" value="${esc(v.cause)}"></div>`
      + `<div class="field"><label>处理措施</label><textarea name="measure">${esc(v.measure)}</textarea></div>`
      + `<div class="field"><label>处理结果</label>${radios('result', ['已修复', '无法修复'], v.result)}`
      + '<div class="hint">无法修复的，请在处理措施中写明原因和后续安排，如外送维修或申请更换。</div></div>'
      + '<button class="btn">提交维修登记</button></form>';
  }
  if (r.rating) {
    body += '<h2>维修评价</h2>' + infoTable([['评价', r.rating], ['意见', esc(r.comment) || '无']]);
  } else if (u.role === '报修人' && r.status === '已完成') {
    body += `<h2 id="rate">维修评价</h2><form method="post" action="/rate"><input type="hidden" name="id" value="${r.id}">`
      + `<div class="field"><label>评价</label>${radios('rating', ['满意', '基本满意', '不满意'], v.rating)}</div>`
      + `<div class="field"><label>意见（选填）</label><input type="text" name="comment" maxlength="100" value="${esc(v.comment)}"></div>`
      + '<button class="btn">提交评价</button></form>';
  }
  body += '<h2>处理记录</h2><div class="narrow">'
    + table(['时间', '人员', '事项'], r.log.map((e) => [when(e.time), esc(userOf(e.who).name), esc(e.text)]), '') + '</div>';
  const list = u.role === '报修人' ? '/mine' : r.status === '待受理' ? '/pending' : '/tasks';
  if (error) ctx.flash = { text: error, error: true };
  return page(ctx, `报修单 ${r.no}`, `${body}<p class="back"><a href="${list}">返回列表</a></p>`, list);
}

R['GET /report'] = [BOTH, (ctx, q, res) => {
  const r = reportOf(q.get('id'));
  if (!r || (ctx.user.role === '报修人' && r.reporter !== ctx.user.id)) return missing(ctx, res, '没有找到这张报修单。');
  return detail(ctx, r);
}];

R['POST /urge'] = [['报修人'], (ctx, f, res) => {
  const r = reportOf(f.get('id'));
  if (!r || r.reporter !== ctx.user.id || r.status === '已完成') return go(ctx, res, '/mine', '这张报修单不能催办。', true);
  r.urges += 1;
  r.log.push({ time: now(), who: ctx.user.id, text: '催办' });
  return go(ctx, res, ctx.referer || '/mine', `已催办报修单 ${r.no}，维修员会尽快处理。`);
}];

R['POST /rate'] = [['报修人'], (ctx, f, res) => {
  const r = reportOf(f.get('id'));
  if (!r || r.reporter !== ctx.user.id || r.status !== '已完成' || r.rating) return go(ctx, res, '/mine', '这张报修单不能评价。', true);
  const v = { rating: f.get('rating'), comment: field(f, 'comment') };
  if (!['满意', '基本满意', '不满意'].includes(v.rating)) return detail(ctx, r, '请选择评价。', v);
  Object.assign(r, v);
  r.log.push({ time: now(), who: ctx.user.id, text: `评价：${v.rating}` });
  return go(ctx, res, `/report?id=${r.id}`, '评价已提交，谢谢您的反馈。');
}];

R['GET /pending'] = [['维修员'], (ctx) => {
  const rows = db.reports.filter((r) => r.status === '待受理')
    .sort((a, b) => (a.urgency === b.urgency ? a.time.localeCompare(b.time) : a.urgency === '紧急' ? -1 : 1))
    .map((r) => [link(r, r.no), deviceText(r), esc(deviceOf(r.device).place), esc(r.symptom), urgent(r.urgency),
      esc(userOf(r.reporter).name), when(r.time), urged(r), postButton('/accept', r.id, '受理')]);
  return page(ctx, '报修受理', table(['报修单号', '设备', '存放位置', '故障现象', '紧急程度', '报修人', '报修时间', '催办', '操作'],
    rows, '目前没有待受理的报修单。'), '/pending');
}];

R['POST /accept'] = [['维修员'], (ctx, f, res) => {
  const r = reportOf(f.get('id'));
  if (!r || r.status !== '待受理') return go(ctx, res, '/pending', '这张报修单已经被受理了。', true);
  Object.assign(r, { status: '维修中', handler: ctx.user.id });
  r.log.push({ time: now(), who: ctx.user.id, text: '受理' });
  return go(ctx, res, '/tasks', `已受理报修单 ${r.no}，维修完成后请登记维修情况。`);
}];

R['GET /tasks'] = [['维修员'], (ctx, q) => {
  const done = q.get('status') === '已完成';
  const tabs = `<div class="tabs"><a href="/tasks"${done ? '' : ' class="on"'}>维修中</a>`
    + `<a href="/tasks?status=已完成"${done ? ' class="on"' : ''}>已完成</a></div>`;
  const rows = db.reports.filter((r) => r.handler === ctx.user.id && r.status === (done ? '已完成' : '维修中'))
    .sort((a, b) => (done ? b.time.localeCompare(a.time) : a.time.localeCompare(b.time)))
    .map((r) => [link(r, r.no), deviceText(r), esc(deviceOf(r.device).place), esc(r.symptom), urgent(r.urgency), when(r.time),
      done ? r.result : urged(r), done ? link(r, '查看') : link(r, '登记', '#record')]);
  return page(ctx, '维修登记', tabs + table(['报修单号', '设备', '存放位置', '故障现象', '紧急程度', '报修时间', done ? '处理结果' : '催办', '操作'],
    rows, done ? '还没有已完成的报修单。' : '目前没有维修中的报修单。'), '/tasks');
}];

R['POST /record'] = [['维修员'], (ctx, f, res) => {
  const r = reportOf(f.get('id'));
  if (!r || r.handler !== ctx.user.id || r.status !== '维修中') return go(ctx, res, '/tasks', '这张报修单不能登记。', true);
  const v = { cause: field(f, 'cause'), measure: field(f, 'measure'), result: f.get('result') };
  if (!v.cause || !v.measure || !['已修复', '无法修复'].includes(v.result)) {
    return detail(ctx, r, '请填写故障原因和处理措施，并选择处理结果。', v);
  }
  Object.assign(r, v, { status: '已完成' });
  r.log.push({ time: now(), who: ctx.user.id, text: `维修登记：${v.result}` });
  return go(ctx, res, '/tasks?status=已完成', `报修单 ${r.no} 的维修情况已登记。`);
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

function refererPath(req) {
  try {
    const u = new URL(req.headers.referer);
    return u.host === req.headers.host ? u.pathname + u.search : null;
  } catch {
    return null;
  }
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
  const ctx = { user, session, flash: session.flash, referer: refererPath(req) };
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
      send(res, 500, html('出错了 - 设备报修系统', '<div class="lone"><h1>出错了</h1><p>系统暂时无法处理这个请求，请稍后再试。</p><p><a href="/">返回首页</a></p></div>'));
    }
  });
});

server.on('error', (err) => {
  console.error(err.code === 'EADDRINUSE' ? `端口 ${PORT} 已被占用，请用环境变量 PORT 换一个端口。` : err.message);
  process.exit(1);
});

load();
server.listen(PORT, '127.0.0.1', () => {
  console.log(`设备报修系统已启动：http://127.0.0.1:${PORT}/ ，数据文件：${DATA_FILE}`);
});
