import {test} from 'node:test';
import assert from 'node:assert/strict';
import {addApplication, changeStatus, summarize, filterApplications} from './model.mjs';
const data = {company:'Example Co', role:'Engineer'};
test('adds trimmed data without mutating original', () => {
  const start = [];
  const result = addApplication(start, {...data, company:' Example Co '}, '1', '2026-12-13');
  assert.equal(start.length, 0);
  assert.equal(result[0].company, 'Example Co');
  assert.equal(result[0].status, 'Saved');
});
test('validates required fields and IDs', () => {
  assert.throws(() => addApplication([], {...data, role:' '}, '1', 'today'));
  assert.throws(() => addApplication([{id:'1'}], data, '1', 'today'));
});
test('updates status and aggregates counts', () => {
  const result = changeStatus(addApplication([], data, '1', 'today'), '1', 'Interview');
  assert.equal(summarize(result).Interview, 1);
  assert.throws(() => changeStatus(result, '1', 'Unknown'));
});
test('filters by search and status', () => {
  const items = addApplication([], data, '1', 'today');
  assert.equal(filterApplications(items, 'example', 'Saved').length, 1);
  assert.equal(filterApplications(items, 'example', 'Offer').length, 0);
});
