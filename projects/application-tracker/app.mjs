import {statuses, addApplication, changeStatus, filterApplications, summarize} from './model.mjs';
const key = 'application-tracker-v1';
const $ = selector => document.querySelector(selector);
let items = [];
try {
  const saved = JSON.parse(localStorage.getItem(key) || '[]');
  if (Array.isArray(saved)) items = saved.filter(item => item && typeof item.company === 'string' && typeof item.role === 'string' && statuses.includes(item.status));
} catch { $('#message').textContent = 'Saved data could not be loaded.'; }
function save(next) {
  items = next;
  try { localStorage.setItem(key, JSON.stringify(items)); }
  catch { $('#message').textContent = 'Storage unavailable — export to keep a backup.'; }
  render();
}
function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
for (const status of statuses) $('#filter').append(el('option', status));
function render() {
  $('#metrics').replaceChildren();
  const counts = summarize(items);
  for (const [status, count] of Object.entries(counts)) {
    const card = el('div', undefined, 'metric');
    card.append(el('span', status), el('strong', count));
    $('#metrics').append(card);
  }
  const list = $('#list');
  list.replaceChildren();
  const filtered = filterApplications(items, $('#search').value, $('#filter').value);
  if (!filtered.length) list.append(el('p', 'No matching opportunities.', 'empty'));
  for (const item of filtered) {
    const row = el('div', undefined, 'entry');
    const details = el('div'); details.append(el('strong', item.role), el('small', item.company));
    const select = el('select'); select.setAttribute('aria-label', 'Status for ' + item.company);
    for (const status of statuses) select.append(el('option', status));
    select.value = item.status;
    select.addEventListener('change', () => save(changeStatus(items, item.id, select.value)));
    row.append(details, el('small', item.date), select);
    list.append(row);
  }
}
$('#add').addEventListener('submit', event => {
  event.preventDefault();
  const data = new FormData(event.target);
  try {
    $('#message').textContent = '';
    save(addApplication(items, {company:data.get('company'), role:data.get('role')}, crypto.randomUUID(), new Date().toISOString().slice(0,10)));
    event.target.reset();
  } catch (error) { $('#message').textContent = error.message; }
});
$('#search').addEventListener('input', render);
$('#filter').addEventListener('change', render);
$('#export').addEventListener('click', () => {
  const url = URL.createObjectURL(new Blob([JSON.stringify(items,null,2)], {type:'application/json'}));
  const link = document.createElement('a'); link.href = url; link.download = 'applications.json';
  link.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
});
render();
