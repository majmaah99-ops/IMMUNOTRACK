import test from 'node:test';
import assert from 'node:assert/strict';
import { validateManualEntry, manualScenarioFromEntries } from './manualInput.js';
import { analyzeScenario } from './immuneEngine.js';

const entry=(id,date,phase,n,l,quality='entered',unit='cells/µL')=>({
  id,date,phase,neutrophils:String(n),lymphocytes:String(l),quality,unit
});
const refs=[
  entry(1,'2026-02-01','baseline',3800,2000),
  entry(2,'2026-02-02','baseline',4000,2000),
  entry(3,'2026-02-03','baseline',4200,2000)
];
const day=(i,quality='verified')=>({
  day:'D'+i,phase:'mission',quality,
  neutrophils:4000+i*100,lymphocytes:2000
});
const sim=(mission)=>({
  readings:[
    {day:'B1',phase:'baseline',neutrophils:3800,lymphocytes:2000,quality:'verified'},
    {day:'B2',phase:'baseline',neutrophils:4000,lymphocytes:2000,quality:'verified'},
    {day:'B3',phase:'baseline',neutrophils:4200,lymphocytes:2000,quality:'verified'},
    ...mission
  ],
  sleepHours:null
});
test('C2: rejects leap-day on a non-leap year and accepts it in a leap year',()=>{
  assert.match(validateManualEntry(entry(1,'2026-02-29','baseline',4,2)),/valid date/);
  assert.equal(validateManualEntry(entry(1,'2028-02-29','baseline',4,2)),null);
});
test('C2: rejects impossible month and malformed date format',()=>{
  assert.match(validateManualEntry(entry(1,'2026-13-01','baseline',4,2)),/valid date/);
  assert.match(validateManualEntry(entry(1,'01-02-2026','baseline',4,2)),/valid date/);
});
test('C2: rejects unknown phase, quality and unit',()=>{
  assert.match(validateManualEntry(entry(1,'2026-02-05','late',4,2)),/phase/);
  assert.match(validateManualEntry(entry(1,'2026-02-05','baseline',4,2,'verified')),/quality/);
  assert.match(validateManualEntry(entry(1,'2026-02-05','baseline',4,2,'entered','unknown')),/unit/);
});
test('C2: accepts missing measurements without invented counts and excludes them',()=>{
  const invalid=entry(4,'2026-02-04','mission','','','missing');
  assert.equal(validateManualEntry(invalid,refs),null);
  const out=manualScenarioFromEntries([...refs,invalid]);
  assert.equal(out.readings.at(-1).neutrophils,null);
  assert.equal(out.readings.at(-1).lymphocytes,null);
  assert.equal(analyzeScenario(out).status,'insufficient');
});
test('C2: a count entered as blank is rejected, even though Number(blank) is zero',()=>{
  assert.match(validateManualEntry(entry(1,'2026-02-04','mission','','2000')),/positive/);
  assert.match(validateManualEntry(entry(1,'2026-02-04','mission','4000','')),/positive/);
});
test('C2: non-finite exponent overflow is rejected before storage',()=>{
  assert.match(validateManualEntry(entry(1,'2026-02-04','mission','1e309','1.5')),/finite/);
});
test('C2: conversion overflow from 10³/µL is rejected even if input is finite',()=>{
  assert.match(validateManualEntry(entry(1,'2026-02-04','mission','1e308','2','entered','10³/µL')),/finite/);
});
test('C2: duplicate date and phase records are rejected regardless of other ID',()=>{
  assert.match(validateManualEntry(entry(99,'2026-02-01','baseline',3900,2000),refs),/already exists/);
});
test('C2: same calendar day cannot be baseline and monitoring when temporal constraints hold',()=>{
  assert.match(validateManualEntry(entry(4,'2026-02-03','mission',4500,2000),refs),/after/);
});
test('C2: baseline cannot be dated later than any current monitoring point',()=>{
  const cur=[...refs,entry(4,'2026-02-04','mission',4500,2000)];
  assert.match(validateManualEntry(entry(5,'2026-02-05','baseline',4200,2000),cur),/predate/);
});
test('C2: chronological sorting normalizes an out-of-order input list',()=>{
  const entries=[entry(2,'2026-02-02','baseline',4,2),entry(1,'2026-02-01','baseline',4,2)];
  const sorted=manualScenarioFromEntries(entries).readings.map(r=>r.day);
  assert.deepEqual(sorted,['2026-02-01','2026-02-02']);
  assert.deepEqual(entries.map(r=>r.date),['2026-02-02','2026-02-01']); // no mutation
});
test('C2: more than 35 percent missing in monitoring causes insufficient status',()=>{
  const mission=Array.from({length:20},(_,i)=>day(i+1,i<8?'missing':'verified'));
  assert.equal(analyzeScenario(sim(mission)).status,'insufficient');
});
test('C2: exactly 35 percent missing does not exceed the demonstration limit',()=>{
  const mission=Array.from({length:20},(_,i)=>day(i+1,i<7?'missing':'verified'));
  assert.equal(analyzeScenario(sim(mission)).status,'review'); // three increasing readings and >18% relative to baseline
});
test('C2: a missing latest reading blocks trend even when missing fraction is below 35 percent',()=>{
  const mission=[day(1),day(2),day(3),day(4,'missing')];
  assert.equal(analyzeScenario(sim(mission)).status,'insufficient');
});
test('C2: an unverified latest high-count sample does not generate an alert',()=>{
  const mission=[day(1),day(2),{day:'D3',phase:'mission',quality:'unverified',neutrophils:20000,lymphocytes:2000}];
  assert.equal(analyzeScenario(sim(mission)).status,'insufficient');
  assert.equal(analyzeScenario(sim(mission)).chart.at(-1).nlr,null);
});
test('C2: temporary manual input retains transparent provenance and has no NASA data blending',()=>{
  const entries=[...refs,entry(4,'2026-02-04','mission',4800,2000)];
  const scenario=manualScenarioFromEntries(entries);
  assert.ok(scenario.readings.every(r=>r.source==='User-entered (not instrument verified)'));
  assert.ok(scenario.readings.every(r=>r.quality==='entered'));
  assert.equal(scenario.mode,'manual');
});

test('C2: insufficient-data explanation never confuses simulated and manual input provenance',()=>{
  const simulated=analyzeScenario(sim([day(1,'missing')]));
  assert.equal(simulated.status,'insufficient');
  assert.match(simulated.message,/synthetic/i);
  assert.doesNotMatch(simulated.message,/User-entered/i);
  const manuallyEntered=manualScenarioFromEntries([...refs,entry(4,'2026-02-04','mission','','','missing')]);
  const manual=analyzeScenario(manuallyEntered);
  assert.equal(manual.status,'insufficient');
  assert.match(manual.message,/User-entered/i);
});
