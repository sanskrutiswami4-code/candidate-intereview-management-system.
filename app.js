// Read the four lists from Python, then draw the page selected in the navigation.
const $ = selector => document.querySelector(selector);
const titles = {
  overview: 'Hiring overview', candidates: 'Candidates', jobs: 'Jobs',
  applications: 'Applications', interviews: 'Interviews', reports: 'Pipeline report'
};
const keys = {candidates: 'candidate_id', jobs: 'job_id', applications: 'application_id', interviews: 'interview_id'};
const colors = ['violet', 'mint', 'peach', 'blue', 'pink', 'gold'];
let data;
let page = 'overview';
let selectedDay = new Date();

function icon(name) {
  return `<svg aria-hidden="true"><use href="/icons.svg#${name}"/></svg>`;
}

// Always escape text typed by the user before including it in HTML.
function safe(value) {
  return String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;').replaceAll('"', '&quot;').replaceAll("'", '&#39;');
}

function dayKey(date) {
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${date.getFullYear()}-${month}-${day}`;
}

function shiftDate(date, days) {
  const next = new Date(date);
  next.setDate(next.getDate() + days);
  return next;
}

function dateLabel(date, options = {day: 'numeric', month: 'short', year: 'numeric'}) {
  return date.toLocaleDateString('en-GB', options);
}

function timeLabel(slot) {
  const [hour, minute] = slot.slice(11).split(':');
  return `${hour % 12 || 12}:${minute} ${hour < 12 ? 'AM' : 'PM'}`;
}

function person(row) {
  const names = row.name.split(/\s+/);
  let initials = names[0][0];
  if (names.length > 1) initials += names[names.length - 1][0];
  const color = colors[row.name.charCodeAt(0) % colors.length];
  return `<div class="person"><span class="avatar ${color}">${safe(initials.toUpperCase())}</span>
    <b>${safe(row.name)}</b></div>`;
}

function badge(stage) {
  return `<span class="badge ${stage.toLowerCase()}">${stage}</span>`;
}

function actionButton(action, label, symbol, primary = true) {
  return `<button type="button" class="button ${primary ? 'primary' : ''}" data-action="${action}">
    ${icon(symbol)}${label}</button>`;
}

function viewAll(target) {
  return `<a class="link" href="#${target}">View all ${icon('arrow')}</a>`;
}

function empty(text) {
  return `<p class="empty">${text}</p>`;
}

// Each column shows one day. Interviews look ahead. Other cards look back.
function weeklyChart(table) {
  const start = table === 'interviews' ? 0 : -6;
  const counts = [];
  for (let i = 0; i < 7; i++) {
    const date = dayKey(shiftDate(new Date(), start + i));
    counts.push(data[table].filter(row => (row.created || row.slot).startsWith(date)).length);
  }
  const label = start === 0 ? 'Interviews today and the next six days' : 'New records in the last seven days';
  const bars = counts.map((count, i) => {
    const height = count * 29 / Math.max(1, ...counts) + 4;
    return `<rect x="${i * 10}" y="${34 - height}" width="6" height="${height}" rx="3"
      opacity="${count ? 1 : 0.18}"/>`;
  });
  return `<svg class="chart" viewBox="0 0 66 34" role="img">
    <title>${label} · ${counts.join(', ')}</title>${bars.join('')}</svg>`;
}

function metrics() {
  return Object.keys(keys).map((table, i) => `
    <a class="panel metric ${colors[i]}" href="#${table}">
      <span class="symbol">${icon(table)}</span>
      <div><span>${titles[table]}</span><strong>${data[table].length}</strong></div>
      ${weeklyChart(table)}
    </a>`).join('');
}

function weekStrip() {
  // A week starts on Monday. Date objects handle month and year boundaries.
  const daysSinceMonday = (selectedDay.getDay() + 6) % 7;
  const monday = shiftDate(selectedDay, -daysSinceMonday);
  let days = '';
  for (let i = 0; i < 7; i++) {
    const date = shiftDate(monday, i);
    const key = dayKey(date);
    const active = key === dayKey(selectedDay);
    const booked = data.interviews.some(item => item.slot.startsWith(key));
    days += `<button data-day="${key}" aria-pressed="${active}" aria-label="${dateLabel(date)}"
      class="${booked ? 'booked' : ''}">${dateLabel(date, {weekday:'short'})}
      <b>${date.getDate()}</b></button>`;
  }
  return `<div class="month">
      <b>${dateLabel(selectedDay, {month:'long', year:'numeric'})}</b>
      <button class="today" data-day="${dayKey(new Date())}">Today</button>
      <button class="square" data-step="-7" aria-label="Previous week">${icon('left')}</button>
      <button class="square" data-step="7" aria-label="Next week">${icon('right')}</button>
    </div><div class="week">${days}</div>`;
}

function agenda() {
  const modes = {'Video': 'video', 'In person': 'pin', 'Phone': 'phone'};
  const meetings = data.interviews.filter(row => row.slot.startsWith(dayKey(selectedDay)));
  const slots = meetings.map((row, i) => `
    <button class="slot ${colors[i % colors.length]}" data-edit="interviews" data-id="${row.interview_id}">
      <time>${timeLabel(row.slot)}</time>
      <span><b>${safe(row.name)}</b><small>${safe(row.title)}</small></span>
      <span class="mode" title="${row.mode}" aria-label="${row.mode}">${icon(modes[row.mode])}</span>
    </button>`).join('');
  return `<section class="panel schedule">
    <div class="panel-heading"><h2>Interview schedule</h2>${viewAll('interviews')}</div>
    ${weekStrip()}<div class="slots">${slots || empty('No interviews on this date.')}</div>
    </section>`;
}

// The dashboard uses a shorter version of the applications table.
function tableHTML(table, rows, compact = false) {
  if (!rows.length) return empty('No records found.');
  const headings = {
    candidates: ['Candidate', 'ID', 'Email', 'Applications'],
    jobs: ['Job title', 'ID', 'Department', 'Applications'],
    applications: compact ? ['Candidate', 'Job title', 'Stage'] : ['Candidate', 'Job title', 'ID', 'Applied', 'Stage'],
    interviews: ['Date & time', 'Candidate', 'Job title', 'Interviewer', 'Mode', 'ID']
  };
  const columns = headings[table].map(name => `<th>${name}</th>`).join('');
  const body = rows.map(row => {
    const id = row[keys[table]];
    let cells;
    if (table === 'candidates') {
      const count = data.applications.filter(a => a.candidate_id === id).length;
      cells = [person(row), id, safe(row.email || '—'), count];
    }
    if (table === 'jobs') {
      const count = data.applications.filter(a => a.job_id === id).length;
      cells = [`<b>${safe(row.title)}</b>`, id, safe(row.department || '—'), count];
    }
    if (table === 'applications') {
      cells = [person(row), safe(row.title)];
      if (!compact) cells.push(id, dateLabel(new Date(row.created + 'T00:00')));
      cells.push(badge(row.stage));
    }
    if (table === 'interviews') {
      cells = [dateLabel(new Date(row.slot.slice(0, 10) + 'T00:00')) + ' · ' + timeLabel(row.slot),
        person(row), safe(row.title), row.interviewer, row.mode, id];
    }
    return `<tr data-edit="${table}" data-id="${id}">${cells.map(cell => `<td>${cell}</td>`).join('')}
      <td><button class="square" aria-label="Edit ${id}">${icon('right')}</button></td></tr>`;
  }).join('');
  return `<div class="table-wrap"><table><thead><tr>${columns}<th aria-label="Edit"></th></tr></thead>
    <tbody>${body}</tbody></table></div>`;
}

function pipeline() {
  const stages = Object.entries(data.counts);
  let start = 0;
  const bars = stages.map(([stage, count]) => {
    const width = 100 * count / (data.applications.length || 1);
    const rect = `<rect class="${stage.toLowerCase()}" x="${start}%" width="${width}%" height="12"/>`;
    start += width;
    return rect;
  });
  const legend = stages.map(([stage, count]) => `
    <a class="stage-link ${stage.toLowerCase()}" href="#applications/${stage}">${stage}<b>${count}</b></a>`);
  return `<section class="panel pipeline">
    <div class="panel-heading"><h2>Hiring pipeline</h2>
    ${page === 'overview' ? '<a class="link" href="#reports">View report ' + icon('arrow') + '</a>' : ''}</div>
    <svg aria-hidden="true">${bars.join('')}</svg><div class="legend">${legend.join('')}</div></section>`;
}

function overview() {
  $('#subtitle').textContent = dateLabel(new Date(), {weekday:'long', day:'numeric', month:'long', year:'numeric'});
  $('#actions').innerHTML = actionButton('applications', 'New application', 'plus', false)
    + actionButton('interviews', 'Schedule interview', 'schedule');
  $('#content').innerHTML = `<section class="metrics">${metrics()}</section>
    <div class="dashboard">
      <section class="panel recent">
        <div class="panel-heading"><h2>Recent applications</h2>${viewAll('applications')}</div>
        ${tableHTML('applications', data.applications.slice(0, 6), true)}
      </section>
      ${agenda()}
    </div>${pipeline()}`;
}

function reports() {
  $('#actions').innerHTML = `<a class="button primary" href="/api/report.csv">${icon('download')}Export CSV</a>`;
  $('#subtitle').textContent = `${data.applications.length} applications across ${data.jobs.length} jobs`;
  const stages = Object.keys(data.counts);
  const rows = data.jobs.map(job => {
    const applications = data.applications.filter(a => a.job_id === job.job_id);
    const counts = stages.map(stage => applications.filter(a => a.stage === stage).length);
    return `<tr><td><b>${safe(job.title)}</b> · ${job.job_id}</td>
      ${counts.map(n => `<td>${n}</td>`).join('')}<td><b>${applications.length}</b></td></tr>`;
  });
  $('#content').innerHTML = `${pipeline()}<section class="panel breakdown">
    <div class="panel-heading"><h2>Applications by job</h2></div>
    <div class="table-wrap"><table><thead><tr><th>Job title</th>
    ${stages.map(s => `<th>${s}</th>`).join('')}<th>Total</th></tr></thead>
    <tbody>${rows.join('')}</tbody></table></div>${rows.length ? '' : empty('No jobs yet.')}</section>`;
}

function filterRows() {
  const term = $('#search').value.trim().toLowerCase();
  const stage = $('#stage-filter')?.value;
  const date = $('#date-filter')?.value;
  const rows = data[page].filter(row => {
    if (stage && row.stage !== stage) return false;
    if (date && !row.slot.startsWith(date)) return false;
    return Object.values(row).some(value => value.toLowerCase().includes(term));
  });
  $('#results').innerHTML = tableHTML(page, rows);
  $('#subtitle').textContent = `${rows.length} of ${data[page].length} records`;
}

function listPage() {
  const labels = {candidates:'Add candidate', jobs:'Add job', applications:'New application', interviews:'Schedule interview'};
  $('#actions').innerHTML = actionButton(page, labels[page], page === 'interviews' ? 'schedule' : 'plus');
  let filter = '';
  if (page === 'applications') {
    const options = Object.keys(data.counts).map(s => `<option>${s}</option>`);
    filter = `<select id="stage-filter" aria-label="Filter by stage"><option value="">All stages</option>${options.join('')}</select>`;
  }
  if (page === 'interviews') filter = '<input id="date-filter" type="date" aria-label="Filter by date">';
  $('#content').innerHTML = `<section class="panel">
    <div class="filters"><label>${icon('search')}<input type="search" id="search" placeholder="Search ${page}…" aria-label="Search ${page}"></label>
    ${filter}<button class="link" data-action="reset">Clear</button></div><div id="results"></div></section>`;
  if (page === 'applications') $('#stage-filter').value = location.hash.split('/')[1] || '';
  $('.filters').addEventListener('input', filterRows);
  filterRows();
}

function render() {
  page = location.hash.slice(1).split('/')[0];
  if (!Object.hasOwn(titles, page)) page = 'overview';
  document.querySelectorAll('nav a').forEach(link => {
    if (link.hash === '#' + page) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  });
  document.title = titles[page] + ' · Shortlist';
  $('#page-title').textContent = titles[page];
  if (page === 'overview') overview();
  else if (page === 'reports') reports();
  else listPage();
}

async function loadData() {
  const response = await fetch('/api/data');
  if (!response.ok) throw new Error('Unable to read the database.');
  data = await response.json();
  render();
}

window.addEventListener('hashchange', () => {
  if (data) render();
  window.scrollTo(0, 0);
});
loadData().catch(() => {
  $('#content').textContent = 'Cannot load records. Start the Python server and refresh this page.';
});
