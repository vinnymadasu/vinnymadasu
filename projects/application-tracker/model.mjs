export const statuses = ['Saved', 'Applied', 'Interview', 'Offer', 'Closed'];

export function addApplication(items, input, id, date) {
  const company = input.company.trim(), role = input.role.trim();
  if (!company || !role) throw new Error('Company and role are required.');
  if (!id || items.some(item => item.id === id)) throw new Error('Unique ID required.');
  return [...items, { id, company, role, status: 'Saved', date }];
}

export function changeStatus(items, id, status) {
  if (!statuses.includes(status)) throw new Error('Invalid status.');
  return items.map(item => item.id === id ? {...item, status} : item);
}

export function filterApplications(items, search, status) {
  const query = search.trim().toLowerCase();
  return items.filter(item => (status === 'All' || item.status === status) &&
    (item.company + ' ' + item.role).toLowerCase().includes(query));
}

export function summarize(items) {
  return Object.fromEntries(statuses.map(status => [status, items.filter(item => item.status === status).length]));
}
