// Stress test and validation oracle for cloudPath math
// Transcribed directly from production asset cloudPath-bjKe-mvB.js

function calculateStep(width, height) {
  return Math.max(6, 0.012 * Math.max(width, height));
}

function generateCloudSvgPath(x, y, width, height, step) {
  const right = x + width;
  const bottom = y + height;
  const corners = [
    [x, y],
    [right, y],
    [right, bottom],
    [x, bottom],
    [x, y]
  ];
  
  let path = `M${x.toFixed(1)} ${y.toFixed(1)}`;
  
  for (let edge = 0; edge < 4; edge++) {
    const [startX, startY] = corners[edge];
    const [endX, endY] = corners[edge + 1];
    const edgeLength = Math.hypot(endX - startX, endY - startY);
    const scallops = Math.max(2, Math.round(edgeLength / step));
    const arcRadius = 0.72 * edgeLength / scallops;
    
    for (let s = 1; s <= scallops; s++) {
      const arcX = startX + (endX - startX) * (s / scallops);
      const arcY = startY + (endY - startY) * (s / scallops);
      path += ` A${arcRadius.toFixed(2)} ${arcRadius.toFixed(2)} 0 0 1 ${arcX.toFixed(1)} ${arcY.toFixed(1)}`;
    }
  }
  
  return `${path} Z`;
}

// Oracle validator
function validateSvgPath(pathStr, expectedX, expectedY) {
  // 1. Check for NaN or Infinity
  if (pathStr.includes('NaN') || pathStr.includes('Infinity')) {
    return { valid: false, reason: 'Contains NaN or Infinity' };
  }

  // 2. Check general SVG path syntax
  const svgPathRegex = /^M\s*(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)((?:\s+A\s*(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+0\s+[01]\s+[01]\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?))+)\s+Z$/;
  const match = pathStr.match(svgPathRegex);
  if (!match) {
    return { valid: false, reason: 'Does not match W3C SVG path regex syntax' };
  }

  const startX = parseFloat(match[1]);
  const startY = parseFloat(match[2]);

  // Check start coordinate matches input (within toFixed(1) precision)
  if (Math.abs(startX - expectedX) > 0.1 || Math.abs(startY - expectedY) > 0.1) {
    return { valid: false, reason: `Start coordinate mismatch: got (${startX}, ${startY}), expected (${expectedX}, ${expectedY})` };
  }

  // Extract all arc endpoints
  const arcSegments = match[3].trim().split(/\s+A\s*/).filter(Boolean);
  if (arcSegments.length < 8) { // Minimum 2 scallops per 4 edges = 8 scallops
    return { valid: false, reason: `Too few arc segments: ${arcSegments.length} < 8` };
  }

  // Check last arc endpoint closes back to start (within toFixed(1) precision)
  const lastArc = arcSegments[arcSegments.length - 1];
  const tokens = lastArc.trim().split(/\s+/);
  const endX = parseFloat(tokens[5]);
  const endY = parseFloat(tokens[6]);
  if (Math.abs(endX - startX) > 0.1 || Math.abs(endY - startY) > 0.1) {
    return { valid: false, reason: `Path does not close to start: start (${startX}, ${startY}), end (${endX}, ${endY})` };
  }

  // Check that arc radii are non-negative
  for (const seg of arcSegments) {
    const t = seg.trim().split(/\s+/);
    const rx = parseFloat(t[0]);
    const ry = parseFloat(t[1]);
    if (rx < 0 || ry < 0) {
      return { valid: false, reason: `Negative arc radius: rx=${rx}, ry=${ry}` };
    }
  }

  return { valid: true, arcCount: arcSegments.length };
}

async function runTestSuite() {
  console.log('=== EMPIRICAL STRESS TEST: cloudPath math ===');
  let failures = 0;
  let testCount = 0;

  // 1. Boundary & Edge Cases
  const testCases = [
    { name: 'Standard 100x100 box', x: 50, y: 50, w: 100, h: 100 },
    { name: 'Large drawing (A0 1189x841)', x: 100, y: 100, w: 1189, h: 841 },
    { name: 'Very large drawing (10000x8000)', x: 0, y: 0, w: 10000, h: 8000 },
    { name: 'Tiny box (10x10)', x: 5, y: 5, w: 10, h: 10 },
    { name: 'Unit box (1x1)', x: 0, y: 0, w: 1, h: 1 },
    { name: 'Zero dimensions (0x0)', x: 0, y: 0, w: 0, h: 0 },
    { name: 'Zero width (0x100)', x: 10, y: 10, w: 0, h: 100 },
    { name: 'Zero height (100x0)', x: 10, y: 10, w: 100, h: 0 },
    { name: 'High aspect ratio horiz (5000x5)', x: 10, y: 10, w: 5000, h: 5 },
    { name: 'High aspect ratio vert (5x5000)', x: 10, y: 10, w: 5, h: 5000 },
    { name: 'Negative coordinates (x=-100, y=-50)', x: -100, y: -50, w: 200, h: 150 },
    { name: 'Negative dimensions (w=-100, h=-100)', x: 100, y: 100, w: -100, h: -100 },
    { name: 'High-precision floats', x: 12.34567, y: 78.91011, w: 234.5678, h: 89.12345 }
  ];

  for (const tc of testCases) {
    testCount++;
    const step = calculateStep(tc.w, tc.h);
    const path = generateCloudSvgPath(tc.x, tc.y, tc.w, tc.h, step);
    const result = validateSvgPath(path, tc.x, tc.y);
    if (!result.valid) {
      failures++;
      console.log(`[FAIL] ${tc.name}: ${result.reason}`);
      console.log(`       Path: ${path.slice(0, 100)}...`);
    } else {
      console.log(`[PASS] ${tc.name} -> step=${step.toFixed(2)}, arcs=${result.arcCount}`);
    }
  }

  // 2. Randomized Stress Harness (10,000 cases)
  console.log('\n--- Running 10,000 Randomized Test Cases ---');
  const t0 = Date.now();
  for (let i = 0; i < 10000; i++) {
    testCount++;
    const x = (Math.random() - 0.5) * 2000;
    const y = (Math.random() - 0.5) * 2000;
    const w = Math.random() * 5000;
    const h = Math.random() * 5000;
    const step = calculateStep(w, h);
    const path = generateCloudSvgPath(x, y, w, h, step);
    const res = validateSvgPath(path, x, y);
    if (!res.valid) {
      failures++;
      if (failures <= 5) {
        console.log(`[FAIL] Random case ${i}: ${res.reason} (x=${x}, y=${y}, w=${w}, h=${h})`);
      }
    }
  }
  const elapsed = Date.now() - t0;
  console.log(`Finished 10,000 random cases in ${elapsed}ms (${(10000 / (elapsed / 1000)).toFixed(0)} paths/sec).`);

  console.log(`\n=== SUMMARY: ${testCount} tests run, ${failures} failures ===`);
  if (failures === 0) {
    console.log('VERDICT: ALL GEOMETRY & STRESS TESTS PASSED EMPIRICALLY!');
  } else {
    console.log(`VERDICT: FAILED with ${failures} failures!`);
  }
}

runTestSuite().catch(console.error);
