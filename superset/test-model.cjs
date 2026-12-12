const assert = require('node:assert/strict');
const { test } = require('node:test');
const { observationMatrix } = require(process.argv[2]);

test('aggregates versioned SQL counts and preserves missing geography and month', () => {
  const matrix = observationMatrix([
    { continent: 'Europe', observation_month: 1, observations: '10', snapshot_version: 'v1' },
    { continent: 'Europe', observation_month: 1, observations: 3, snapshot_version: 'v1' },
    { continent: 'Europe', observation_month: 12, observations: 2, snapshot_version: 'v1' },
    { continent: '', observation_month: null, observations: 5, snapshot_version: 'v1' },
  ]);
  const europe = matrix.values[matrix.labels.indexOf('Europe')];
  assert.equal(europe[0], 13);
  assert.equal(europe[1], 0);
  assert.equal(europe[11], 2);
  assert.equal(matrix.values[matrix.labels.indexOf('Unknown')][12], 5);
  assert.equal(matrix.total, 20);
  assert.deepEqual(matrix.versions, ['v1']);
});

test('empty SQL results contain no observations or snapshot claims', () => {
  const matrix = observationMatrix([]);
  assert.equal(matrix.total, 0);
  assert.deepEqual(matrix.versions, []);
  assert.ok(matrix.values.flat().every(count => count === 0));
});
