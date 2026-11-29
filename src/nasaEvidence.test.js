import test from 'node:test';
import assert from 'node:assert/strict';
import { nasaEvidence, summarizeNasaEvidence } from './nasaEvidence.js';

test('four traceable source identifiers are present', () => {
  assert.equal(nasaEvidence.samples.length, 4);
  assert.ok(nasaEvidence.samples.every(r=>r.sampleId.startsWith('C001_whole-blood_')));
});
test('NLR derives from source cell counts and does not use 2.27 placeholder', () => {
  const out = summarizeNasaEvidence();
  assert.equal(out.samples[0].nlr, 2349 / 2241);
  assert.equal(out.samples[1].nlr, 2998 / 1859);
  assert.equal(out.samples[2].nlr, 3570 / 2667);
  assert.equal(out.samples[3].nlr, 2685 / 1640);
  assert.notEqual(out.preflightMedian, 2.27);
});
test('preflight reference only uses the same anonymized subject before flight', () => {
  const out = summarizeNasaEvidence();
  assert.equal(out.preflightMedian, 3570 / 2667);
  assert.ok(out.changePercent > 0);
  assert.ok(out.samples[3].phase.startsWith('Postflight'));
});
test('NASA-origin mirrored source has verified primary byte-match metadata', () => {
  assert.match(nasaEvidence.provenance, /mirror/i);
  assert.match(nasaEvidence.provenance, /byte-for-byte/i);
  assert.equal(nasaEvidence.verification.status, 'primary-byte-match-confirmed');
  assert.equal(nasaEvidence.verification.bytes, 9317);
  assert.equal(nasaEvidence.verification.sha256, '32e4f9c97d3b636b5d5c2e72dab8c4d3319dee64c437508b092dad04603b2b8f');
  assert.ok(nasaEvidence.verification.primaryDownloadUrl.startsWith('https://osdr.nasa.gov/'));
  assert.ok(nasaEvidence.verification.evidenceRunUrl.includes('/actions/runs/46290777116'));
  assert.ok(nasaEvidence.sourceUrl.includes('OSD-569'));
});
