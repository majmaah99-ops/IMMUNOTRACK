import test from 'node:test';
import assert from 'node:assert/strict';
import { calculateNLR, computeBaseline, analyzeScenario } from './immuneEngine.js';
import { manualScenarioFromEntries } from './manualInput.js';
import { nasaEvidence, summarizeNasaEvidence } from './nasaEvidence.js';

// C1: additional independent arithmetic vectors, boundary behavior and output invariants.
test('C1: four Inspiration4 example ratios match independent arithmetic for hard-coded rows', () => {
  const expectedRatios = [2349 / 2241, 2998 / 1859, 3570 / 2667, 2685 / 1640];
  nasaEvidence.samples.forEach((sample, index) => {
    assert.ok(Math.abs(calculateNLR(sample.neutrophils, sample.lymphocytes) - expectedRatios[index]) < 1e-12);
  });
});
test('C1: sample-specific preflight baseline uses three C001 readings only', () => {
  const d = summarizeNasaEvidence();
  const expected = [2349 / 2241, 2998 / 1859, 3570 / 2667].sort((a,b) => a-b)[1];
  assert.ok(Math.abs(d.preflightMedian - expected) < 1e-12);
  assert.ok(Math.abs(d.changePercent - 100 * ((2685 / 1640) / expected - 1)) < 1e-10);
});
test('C1: normalizing absolute counts in two compatible units preserves a unitless NLR', () => {
  const a = manualScenarioFromEntries([{id:1, date:'2026-01-01',phase:'baseline',quality:'entered',unit:'10³/µL',neutrophils:'4.25',lymphocytes:'1.7'}]).readings[0];
  const b = manualScenarioFromEntries([{id:2, date:'2026-01-01',phase:'baseline',quality:'entered',unit:'cells/µL',neutrophils:'4250',lymphocytes:'1700'}]).readings[0];
  assert.equal(calculateNLR(a.neutrophils,a.lymphocytes),calculateNLR(b.neutrophils,b.lymphocytes));
});
test('C1: zero neutrophils over nonzero lymphocytes is numerically zero, not invalid', () => {
  assert.equal(calculateNLR(0,2000),0);
});
test('C1: floating precision ratio preserves expected tolerances', () => {
  const actual = calculateNLR(4.2,1.4);
  assert.ok(Math.abs(actual - 3) < 1e-12);
});
test('C1: even-sized eligible baseline is arithmetic mean of the two middle values', () => {
  assert.equal(computeBaseline([{nlr:9},{nlr:2},{nlr:4},{nlr:8}]),6);
});
test('C1: extreme outlier does not dominate median baseline', () => {
  assert.equal(computeBaseline([{nlr:1.7},{nlr:1.8},{nlr:1.9},{nlr:200},{nlr:1.6}]),1.8);
});
test('C1: non-finite and negative readings do not enter the reference median', () => {
  assert.equal(computeBaseline([{nlr:2},{nlr:3},{nlr:4},{nlr:NaN},{nlr:Infinity},{nlr:-10}]),3);
});
test('C1: division overflow returns null instead of an infinite ratio', () => {
  assert.equal(calculateNLR(Number.MAX_VALUE, Number.MIN_VALUE),null);
});
test('C1: zero baseline cannot cause a percentage calculation or alert', () => {
  const entries=[
    {day:'B1',phase:'baseline',neutrophils:0,lymphocytes:2,quality:'verified'},
    {day:'B2',phase:'baseline',neutrophils:0,lymphocytes:2,quality:'verified'},
    {day:'B3',phase:'baseline',neutrophils:0,lymphocytes:2,quality:'verified'},
    {day:'D1',phase:'mission',neutrophils:2,lymphocytes:2,quality:'verified'}
  ];
  const out=analyzeScenario({readings:entries,sleepHours:null});
  assert.equal(out.status,'insufficient');
  assert.equal(out.changePercent,null);
});
