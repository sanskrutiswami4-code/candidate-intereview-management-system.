// Form names match the arguments of the Python service functions.
const editor = $('#editor');
const form = $('#record-form');
let endpoint;
let currentTable;
let currentId;
let noticeTimer;

function inputField(label, name, value = '', type = 'text', optional = false) {
  return `<label>${label}${optional ? ' <small>(optional)</small>' : ''}
    <input type="${type}" name="${name}" value="${safe(value)}" maxlength="100"
    ${optional ? '' : 'required'}></label>`;
}

function selectField(label, name, choices, selected = '') {
  const options = choices.map(([value, text]) =>
    `<option value="${safe(value)}" ${value === selected ? 'selected' : ''}>${safe(text)}</option>`);
  return `<label>${label}<select name="${name}" required>
    <option value="">Choose ${label.toLowerCase()}</option>${options.join('')}</select></label>`;
}

function showForm(path, title, fields, submitLabel) {
  endpoint = path;
  $('#dialog-title').textContent = title;
  $('#fields').innerHTML = fields;
  $('#save').textContent = submitLabel;
  $('#save').hidden = !path;
  $('#delete').hidden = !currentId || path === 'delete';
  $('#save').classList.toggle('red', path === 'delete');
  $('#error').textContent = '';
  if (!editor.open) editor.showModal();
  const first = $('#fields input:not([type=hidden]), #fields select, #fields button');
  if (first) first.focus();
}

function openRecord(table, id = '') {
  currentTable = table;
  currentId = id;
  const row = data[table].find(item => item[keys[table]] === id) || {};
  const hiddenId = `<input type="hidden" name="${keys[table]}" value="${id}">`;
  if (table === 'candidates') {
    const fields = (id ? hiddenId : inputField('Candidate ID', 'candidate_id'))
      + inputField('Full name', 'name', row.name)
      + inputField('Email', 'email', row.email, 'email', true);
    showForm(id ? 'edit-candidate' : 'add-candidate', id ? 'Edit candidate · ' + id : 'Add candidate',
      fields, id ? 'Save changes' : 'Add candidate');
  }
  if (table === 'jobs') {
    const fields = (id ? hiddenId : inputField('Job ID', 'job_id'))
      + inputField('Job title', 'title', row.title)
      + inputField('Department', 'department', row.department, 'text', true);
    showForm(id ? 'edit-job' : 'add-job', id ? 'Edit job · ' + id : 'Add job',
      fields, id ? 'Save changes' : 'Add job');
  }
  if (table === 'applications' && !id) {
    if (!data.candidates.length || !data.jobs.length) {
      const next = data.candidates.length ? 'jobs' : 'candidates';
      return showForm('', 'New application', '<p>Add a candidate and a job before creating an application.</p>'
        + actionButton(next, next === 'jobs' ? 'Add job' : 'Add candidate', 'plus'), '');
    }
    const candidates = data.candidates.map(c => [c.candidate_id, c.name + ' · ' + c.candidate_id]);
    const jobs = data.jobs.map(j => [j.job_id, j.title + ' · ' + j.job_id]);
    showForm('apply', 'New application', selectField('Candidate', 'candidate_id', candidates)
      + selectField('Job', 'job_id', jobs) + '<p>New applications start at the Applied stage.</p>', 'Create application');
  }
  if (table === 'applications' && id) {
    const options = Object.keys(data.counts).map(stage => [stage, stage]);
    showForm('stage', 'Application · ' + id, hiddenId
      + `<p><b>${safe(row.name)} · ${row.candidate_id}</b><br>${safe(row.title)} · ${row.job_id}</p>`
      + selectField('Stage', 'stage', options, row.stage)
      + actionButton('book', 'Schedule interview', 'schedule', false), 'Save stage');
  }
  if (table === 'interviews') interviewForm(row);
}

function interviewForm(row) {
  if (!data.applications.length) {
    return showForm('', 'Schedule interview', '<p>Create an application before booking a time.</p>'
      + actionButton('applications', 'New application', 'plus'), '');
  }
  const choices = data.applications.map(a => [a.application_id, a.name + ' · ' + a.title + ' · ' + a.application_id]);
  const modes = data.modes.map(mode => [mode, mode]);
  const date = row.slot ? row.slot.slice(0, 10) : dayKey(page === 'overview' ? selectedDay : new Date());
  const time = row.slot ? row.slot.slice(11) : '10:00';
  let fields = selectField('Application', 'application_id', choices, row.application_id);
  if (row.interview_id) {
    fields = `<p><b>${safe(row.name)}</b><br>${safe(row.title)} · ${row.application_id}</p>
      <input type="hidden" name="application_id" value="${row.application_id}">
      <input type="hidden" name="interview_id" value="${row.interview_id}">`;
  }
  fields += inputField('Interviewer ID', 'interviewer', row.interviewer)
    + `<div class="split">${inputField('Date', 'date', date, 'date')}${inputField('Time', 'time', time, 'time')}</div>`
    + selectField('Interview mode', 'mode', modes, row.mode || 'Video');
  showForm('schedule', row.interview_id ? 'Reschedule · ' + row.interview_id : 'Schedule interview',
    fields, row.interview_id ? 'Save changes' : 'Schedule interview');
}

// Handle clicks even after a table has been redrawn.
document.addEventListener('click', event => {
  const target = event.target.closest('[data-edit], [data-action], [data-day], [data-step]');
  if (!target) return;
  event.preventDefault();
  const {edit, id, action, day, step} = target.dataset;
  if (edit) openRecord(edit, id);
  if (action && Object.hasOwn(keys, action)) openRecord(action);
  if (action === 'close') target.closest('dialog').close();
  if (action === 'guide') $('#help').showModal();
  if (action === 'reset') {
    if (location.hash.includes('/')) location.hash = page;
    else listPage();
  }
  if (day || step) {
    selectedDay = day ? new Date(day + 'T12:00') : shiftDate(selectedDay, Number(step));
    overview();
  }
  if (action === 'book') {
    const applicationId = currentId;
    currentTable = 'interviews';
    currentId = '';
    interviewForm({application_id: applicationId});
  }
  if (action === 'delete') {
    showForm('delete', 'Delete ' + currentId + '?', `
      <p>This permanently removes the record. Linked records are protected.</p>
      <input type="hidden" name="table" value="${currentTable}">
      <input type="hidden" name="code" value="${currentId}">`, 'Delete record');
  }
});

form.addEventListener('submit', async event => {
  event.preventDefault();
  if (!endpoint || $('#save').disabled) return;
  const fields = Object.fromEntries(new FormData(form));
  if (endpoint === 'schedule') {
    fields.slot = fields.date + ' ' + fields.time;
    delete fields.date;
    delete fields.time;
  }
  $('#save').disabled = true;
  $('#error').textContent = '';
  try {
    const response = await fetch('/api/' + endpoint, {
      method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(fields)
    });
    const result = await response.json();
    if (!response.ok) {
      $('#error').textContent = result.error;
      return;
    }
    editor.close();
    if (fields.slot) selectedDay = new Date(fields.slot.slice(0, 10) + 'T12:00');
    $('#notice').textContent = result.message;
    $('#notice').hidden = false;
    clearTimeout(noticeTimer);
    noticeTimer = setTimeout(() => $('#notice').hidden = true, 3500);
    await loadData();
  } catch {
    const message = 'Connection lost. Refresh to check whether the record was saved.';
    if (editor.open) $('#error').textContent = message;
    else $('#content').textContent = message;
  } finally {
    $('#save').disabled = false;
  }
});
