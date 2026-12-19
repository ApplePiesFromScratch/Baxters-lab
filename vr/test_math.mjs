// test_math.mjs — run the playground's own math, extracted from index.html.
// V: the exact JS text in index.html. G: extraction + node execution.
// θ: heading-pair books a^2+b^2 == 625^latch exactly, float drift finite
// and priced, conduit books close, settle stable within one grain of 125/17.
// Plant: heading 7n -> 8n must break the books (norm factor 640, not 625).
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const here = dirname(fileURLToPath(import.meta.url));
const html = readFileSync(join(here, 'index.html'), 'utf8');

function extract(src, startMark, endMark) {
  const a = src.indexOf(startMark), b = src.indexOf(endMark, a);
  if (a < 0 || b < 0) throw new Error(`extract failed: ${startMark}`);
  return src.slice(a, b);
}

function runMath(src, turns) {
  const pairBlock = extract(src, 'function rotPair', '// ---------- scene');
  const settleBlock = extract(src, 'const EDGES', '// Station 3');
  const conduitBlock = extract(src, 'const NPLACES', '// ---------- in-scene readout');
  const code = `
    ${pairBlock}
    let exactVec = [1n, 0n];
    let normBooks = 1n;
    let floatAngle = 0;
    const STEP_ANGLE = Math.atan2(24, 7);
    let drift = 0, booksClose = true;
    const t0 = Date.now();
    for (let k = 0; k < ${turns}; k++) {
      exactVec = rotPair(exactVec);
      normBooks *= 625n;
      if (exactVec[0]*exactVec[0] + exactVec[1]*exactVec[1] !== normBooks) booksClose = false;
      floatAngle += STEP_ANGLE;
      const exactAngle = pairAngle(exactVec);
      drift = Math.abs(((floatAngle - exactAngle) % (2*Math.PI) + 3*Math.PI) % (2*Math.PI) - Math.PI);
    }
    const msPerLatch = (Date.now() - t0) / ${turns};
    ${settleBlock.replace(/const placeMeshes[\s\S]*?function settleOnce/, 'function settleOnce')}
    for (let k = 0; k < 400; k++) settleOnce();
    const settleOut = pot[5];
    for (let k = 0; k < 100; k++) settleOnce();
    const settleStable = pot[5] === settleOut;
    ${conduitBlock.replace(/const qMeshes[\s\S]*?let clampBooks/, 'let clampBooks')}
    let conduitClose = true;
    for (let k = 0; k < 200; k++) {
      conduitOnce();
      const total = q.reduce((a, b) => a + b, 0);
      if (total !== 1000 + clampBooks) conduitClose = false;
    }
    return { booksClose, drift, settleOut, settleStable, conduitClose, msPerLatch };
  `;
  return new Function(code)();
}

const TURNS = 2000;
const r = runMath(html, TURNS);
let ok = true;
const line = (name, pass, extra='') => { console.log(`${pass ? 'PASS' : 'FAIL'} MATH-${name} ${extra}`); ok &&= pass; };
line('heading_books_close', r.booksClose === true, `(a^2+b^2 == 625^latch at every one of ${TURNS} turns)`);
line('float_drift_priced', Number.isFinite(r.drift) && r.drift > 0 && r.drift < 1e-6, `(drift after ${TURNS} latches: ${r.drift.toExponential(3)} rad; finite = reading-overflow regression held)`);
line('latch_cost', r.msPerLatch < 5, `(${r.msPerLatch.toFixed(3)} ms/latch average over ${TURNS} turns incl. books check; headset budget at 4 latches/s is 250 ms)`);
line('settle_limit', Math.abs(r.settleOut - 125/17) < 1/1024 && r.settleStable, `(out ${r.settleOut.toFixed(6)} within one grain of 125/17 = ${(125/17).toFixed(6)}, stable on grid; residual 6/17 priced)`);
line('conduit_books_close', r.conduitClose === true, '(total == 1000 + clampBooks for 200 latches)');

const planted = runMath(html.replace('7n*v[0]', '8n*v[0]'), 50);
line('plant_heading_breaks_books', planted.booksClose === false, '(8:24 plant must flip the books test)');

// stations 4-7 math, extracted from the pure block
const s47 = extract(html, '// ---------- station 4-7 math', '// ---------- stations 4-7 scene');
const pairBlock = extract(html, 'function rotPair', '// ---------- scene');
const r47 = new Function(`
  ${pairBlock}
  ${s47}
  let ringOk = true, ghostErr = 0;
  for (let k = 0; k < 500; k++) { const s = ringStepMath(); if (!s.booksClose) ringOk = false; ghostErr = s.ghostErr; }
  let champGrid = true;
  for (let x = 0; x <= 50; x++) if (champion(x) !== true) champGrid = false;
  const champOutside = champion(51);
  const ref = reading7(-1), ok2 = reading7(2);
  const betaRate = rateAt(2, true), secRate = rateAt(2, false);
  return { ringOk, ghostErr, champGrid, champOutside, ref, ok2, betaRate, secRate };
`)();
line('ring_books_close', r47.ringOk === true, '(S4 exact pair books close 500 turns)');
line('ghost_drifts', r47.ghostErr > 0, `(S4 float32 ghost |v|^2 err ${r47.ghostErr.toExponential(3)} after 500 turns)`);
line('champion_grid_agrees', r47.champGrid === true, '(S6 champion agrees with True on 0..50)');
line('champion_splits_outside', r47.champOutside === false, '(S6 champion(51)=false: agreement was not identity)');
line('refusal_is_reading', r47.ref.refused === true && Math.abs(r47.ok2.v - 2/3) < 1e-12, '(S7 x=-1 REFUSED; x=2 reads 2/3)');
line('rate_is_gauge_reading', Math.abs(r47.betaRate - 1/9) < 1e-12 && Math.abs(r47.secRate - r47.betaRate) > 0.01, `(S5 beta rate ${r47.betaRate.toFixed(4)} vs secant ${r47.secRate.toFixed(4)} at same x)`);

// v4 gaze dwell logic, extracted from the pure block. Sealed semantics:
// a pad fires after 1200 ms accumulated on that one pad (the acquisition
// frame resets), once per gaze visit; switching pads or looking away
// resets accumulation — readings from two pads never merge.
const dwellBlock = extract(html, '// ---------- gaze dwell logic', '// ---------- gaze pads');
function runDwell(src) {
  return new Function(`
    ${src}
    let s = {id:null, acc:0, fired:false};
    let fires = 0, earlyFire = false, switchFire = false;
    // Restated 2026-12-14 with case: the first probe sequence placed the
    // early-fire check after the zero-dwell plant's fire point and let the
    // merge plant fire before the switch probe — both plants read clean
    // because the probes stood in the wrong place (hunt where you read).
    let r = dwellStep(s, 'A', 0); s = r.state; if (r.fire) earlyFire = true;   // acquire A
    r = dwellStep(s, 'A', 1199); s = r.state; if (r.fire) earlyFire = true;    // acc 1199
    r = dwellStep(s, 'B', 1); s = r.state; if (r.fire) switchFire = true;      // switch resets
    r = dwellStep(s, 'B', 1200); s = r.state; if (r.fire) fires++;          // B full dwell
    r = dwellStep(s, 'B', 3000); s = r.state; if (r.fire) fires++;          // no refire
    r = dwellStep(s, null, 16); s = r.state;                  // look away
    r = dwellStep(s, 'A', 1200); s = r.state; if (r.fire) fires++;          // acquire frame only
    r = dwellStep(s, 'A', 1200); s = r.state; if (r.fire) fires++;          // A fires again
    return { fires, earlyFire, switchFire };
  `)();
}
const dw = runDwell(dwellBlock);
line('dwell_fires_once_per_visit', dw.fires === 2, `(fires ${dw.fires}: B once, A once after re-acquire)`);
line('dwell_no_early_fire', dw.earlyFire === false, '(no fire at 1199 ms accumulated)');
line('dwell_switch_resets', dw.switchFire === false, '(switching pads mid-dwell does not inherit accumulation)');
const dwPlant0 = runDwell(dwellBlock.replace('DWELL_MS = 1200', 'DWELL_MS = 0'));
line('plant_zero_dwell_fires_early', dwPlant0.earlyFire === true, '(DWELL_MS=0 plant must flip the early-fire test)');
const dwPlantMerge = runDwell(dwellBlock.replace('targetId !== state.id', 'false'));
line('plant_merged_pads_fire_on_switch', dwPlantMerge.switchFire === true, '(no-reset plant must flip the switch test)');

// stations 8-10 math, extracted from the pure block (v6: Lux's toys)
const s810 = extract(html, '// ---------- station 8-10 math', '// ---------- stations 8-10 scene');
function run810(src) {
  return new Function(`
    ${src}
    function loveRun(opts, steps){
      let st = {A:1000, I:1000, S:1000}, r = null;
      for (let k=0;k<steps;k++){ r = loveStep(st, opts); st = {A:r.A, I:r.I, S:r.S}; }
      return r;
    }
    const balanced = loveRun({dA:10, dI:-5, dS:-5, compensate:false, floor:false}, 50);
    const decay = loveRun({dA:0, dI:0, dS:-20, compensate:false, floor:false}, 50);
    const comp = loveRun({dA:0, dI:0, dS:-20, compensate:true, floor:false}, 50);
    const floored = loveRun({dA:0, dI:0, dS:-20, compensate:true, floor:true}, 50);
    const anxXX3 = anxiousRead(0, 3), anxXX0 = anxiousRead(0, 0);
    const anxFix = anxiousRead(1, 2), anxLiar = anxiousRead(2, 0);
    const anxPie1 = anxiousRead(3, 1.0), anxPie2 = anxiousRead(3, 1.2);
    const anxDeco = anxiousRead(4, 2);
    function mycRun(seed){
      let reached = MYC_NODES.map(()=>false); reached[seed] = true;
      let steps = 0;
      while (!myceliumStable(reached) && steps < 20){ reached = myceliumStep(reached); steps++; }
      return {n: reached.filter(Boolean).length, steps, stable: myceliumStable(reached)};
    }
    const mycJames = mycRun(0), mycNova = mycRun(5);
    return { balanced, decay, comp, floored, anxXX3, anxXX0, anxFix, anxLiar,
             anxPie1, anxPie2, anxDeco, mycJames, mycNova };
  `)();
}
const r810 = run810(s810);
line('love_balanced_holds', r810.balanced.L === 3000 && r810.balanced.balance === true && !r810.balanced.dead,
  `(rates sum 0 for 50 latches: L=${r810.balanced.L/100} holds exactly)`);
line('love_collapse_decays', r810.decay.L === 2000 && r810.decay.S === 0 && r810.decay.dead === true,
  `(S collapses uncompensated: L 30->${r810.decay.L/100}, S dead)`);
line('love_comp_holds_total_not_component', r810.comp.L === 3000 && r810.comp.S === 0 && r810.comp.dead === true,
  `(compensation holds L=${r810.comp.L/100} but S still dies: balance is not a floor)`);
line('love_floor_stable', r810.floored.dead === false && r810.floored.S > 0,
  `(compensation + replenishment floor: S=${r810.floored.S/100} alive, L=${r810.floored.L/100})`);
line('anxious_xx_reads_and_refuses', r810.anxXX3.status === 'READING' && r810.anxXX0.status === 'REFUSED' && r810.anxXX0.premiseUsed === true,
  '(x/x reads at x=3, refuses premise-fails at x=0)');
line('anxious_fixed_point', r810.anxFix.status === 'READING' && r810.anxFix.premiseUsed === true,
  '(y=1+y/2 reads its fixed point, premise flips at y=3)');
line('anxious_liar_refuses', r810.anxLiar.status === 'REFUSED',
  '(y=1-y oscillates: REFUSED no-fixed-point)');
line('anxious_pie_flips', r810.anxPie1.status === 'READING' && r810.anxPie2.status === 'REFUSED',
  '(pie margin reads at threshold 1.0, refuses at 1.2)');
line('anxious_decorative_refused', r810.anxDeco.status === 'REFUSED' && r810.anxDeco.premiseUsed === false,
  '(1=1 refused premise-unused: a premise that never flips links nothing)');
line('mycelium_reaches_all', r810.mycJames.n === 10 && r810.mycJames.stable === true && r810.mycNova.n === 10,
  `(seed James: 10/10 carriers in ${r810.mycJames.steps} hops, stable; seed Nova: 10/10 in ${r810.mycNova.steps})`);
const r810PlantComp = run810(s810.replace('if (opts.compensate)', 'if (false)'));
line('plant_no_compensation_decays', r810PlantComp.comp.L === 2000,
  '(compensation-disabled plant must flip the holds-total test)');
const r810PlantPremise = run810(s810.replace('x=>x!==0', 'x=>true'));
line('plant_premise_always_true_reads_zero', r810PlantPremise.anxXX0.status !== 'REFUSED' || r810PlantPremise.anxXX0.premiseUsed === false,
  '(premise-always-true plant must flip the x=0 refusal)');
const r810PlantSpread = run810(s810.replace('if (reached[a]) next[b] = true;', 'if (false) next[b] = true;'));
line('plant_no_spread_strands_pattern', r810PlantSpread.mycNova.n < 10,
  '(one-way-spread plant must flip the reaches-all test from Nova)');

// station 11 math, extracted from the pure block (v7: morning brief).
// Sealed semantics: paging clamps at both ends; a press past the last
// page (or before the first) is refused and the index does not move —
// the reader never loses their place to a wrap. An empty brief refuses.
const s11 = extract(html, '// ---------- station 11 math', '// ---------- station 11 scene');
function runBrief(src) {
  return new Function(`
    ${src}
    const n = BRIEF_PAGES.length;
    const titles = BRIEF_PAGES.map(p => p.title);
    const maxLines = Math.max(...BRIEF_PAGES.map(p => p.lines.length));
    const maxChars = Math.max(...BRIEF_PAGES.flatMap(p => p.lines.map(s => s.length)));
    let idx = 0, seq = [0], refusals = 0;
    for (let k = 0; k < n + 2; k++) { const r = briefPageStep(idx, 1, n); idx = r.idx; if (r.refused) refusals++; seq.push(idx); }
    const atEnd = idx;
    for (let k = 0; k < n + 2; k++) { const r = briefPageStep(idx, -1, n); idx = r.idx; if (r.refused) refusals++; }
    const empty = briefPageStep(0, 1, 0);
    return { n, titles, maxLines, maxChars, seq, atEnd, backAtStart: idx, refusals,
             emptyRefused: empty.refused, msg0: briefMsg(0, n) };
  `)();
}
const rb = runBrief(s11);
line('brief_pages_present', rb.n === 5 && rb.titles[0].startsWith('OVERNIGHT') && rb.titles[4] === 'NEXT STEP',
  `(${rb.n} pages: ${rb.titles.join(' / ')})`);
line('brief_lines_fit_board', rb.maxLines <= 9 && rb.maxChars <= 48,
  `(max ${rb.maxLines} lines/page, max ${rb.maxChars} chars/line: board canvas budget)`);
line('brief_paging_clamps', rb.atEnd === rb.n - 1 && rb.backAtStart === 0 && rb.refusals === 6,
  `(walked to p${rb.atEnd + 1}, back to p1; 3 boundary refusals each end, index never wraps)`);
line('brief_empty_refuses', rb.emptyRefused === true, '(n=0 brief refuses instead of reading a missing page)');
line('brief_msg_names_page', rb.msg0.includes('p1/5') && rb.msg0.includes('OVERNIGHT'),
  `(readout line: "${rb.msg0}")`);
const rbPlantWrap = runBrief(s11.replace('next > n-1', 'next > n+99'));
line('plant_no_clamp_walks_off_end', rbPlantWrap.atEnd > rb.n - 1,
  '(clamp-removal plant must flip the paging test)');
const rbPlantTitle = runBrief(s11.replace("title: 'NEXT STEP'", "title: 'NEXT STOP'"));
line('plant_page_title_change_flips', rbPlantTitle.titles[4] !== 'NEXT STEP',
  '(renamed-page plant must flip the pages-present reading)');

console.log('test_math:', ok ? 'PASS' : 'FAIL');
process.exit(ok ? 0 : 1);
