import https from 'https';

const ASSETS = [
  'api-W--NM2cO.js',
  'DrawingViewer-DlcaWWLy.js',
  'ModelViewer-Dohl3CNR.js',
  'datumPicks-BJFBBy8j.js',
  'cloudPath-bjKe-mvB.js',
  'rolldown-runtime-BWaJ3C7D.js',
  'chakra-COV5NFua.js',
  'react-vendor-BXgfGNdR.js',
  'query-CCyoJZ7b.js',
  'pdf-BjzfycQs.js',
  'pdfWorker-CnlViNrg.js',
  'pinStyle-IbkyJY8v.js',
  'sceneUtils-ChwnoZID.js',
  'MatingCheckPage-BhCgGhrl.js',
  'DrawingEditor-DpIUJBjz.js',
  'JsonToDrawingPage-C7Q_fPpJ.js',
  'StepGeneratorPage-C4-OLeDI.js',
  'DrawingGeneratorPage-DiIfIIBi.js',
  'EvalsPage-BBRiZLdE.js',
  'AutodraftCritiquesPage-DARHMOaK.js',
  'AdminUserListPage-C1XsY1ej.js'
];

function fetchUrl(url, options = {}) {
  return new Promise((resolve, reject) => {
    const req = https.request(url, options, (res) => {
      let data = '';
      res.on('data', chunk => { data += chunk; });
      res.on('end', () => {
        resolve({
          statusCode: res.statusCode,
          headers: res.headers,
          body: data
        });
      });
    });
    req.on('error', reject);
    req.on('timeout', () => { req.destroy(); reject(new Error('Timeout')); });
    if (options.body) {
      req.write(options.body);
    }
    req.end();
  });
}

async function verifyAssets() {
  console.log('=== 1. VERIFYING PRODUCTION BUNDLE ASSETS ===');
  const results = [];
  for (const asset of ASSETS) {
    const url = `https://www.clearhandoff.com/assets/${asset}`;
    try {
      const res = await fetchUrl(url, { method: 'GET', timeout: 10000 });
      const passed = res.statusCode === 200 && res.body.length > 0;
      results.push({
        asset,
        status: res.statusCode,
        length: res.body.length,
        contentType: res.headers['content-type'],
        passed,
        bodySnippet: res.body.slice(0, 100)
      });
      console.log(`[${passed ? 'PASS' : 'FAIL'}] ${asset} -> HTTP ${res.statusCode}, ${res.body.length} bytes`);
    } catch (err) {
      results.push({ asset, error: err.message, passed: false });
      console.log(`[FAIL] ${asset} -> Error: ${err.message}`);
    }
  }
  return results;
}

async function verifyKeyAssetContents() {
  console.log('\n=== 2. VERIFYING SPECIFIC CLAIMS IN ASSETS ===');
  // Check api-W--NM2cO.js
  const apiRes = await fetchUrl('https://www.clearhandoff.com/assets/api-W--NM2cO.js');
  console.log(`api-W--NM2cO.js loaded: ${apiRes.body.length} bytes`);
  
  const apiChecks = [
    { name: '/api/auth/login/', present: apiRes.body.includes('/api/auth/login/') },
    { name: '/api/auth/check-email/', present: apiRes.body.includes('/api/auth/check-email/') },
    { name: '/api/drawings/direct-upload/', present: apiRes.body.includes('/api/drawings/direct-upload/') },
    { name: '/api/mating-checks/', present: apiRes.body.includes('/api/mating-checks/') },
    { name: '/api/drawing-documents/', present: apiRes.body.includes('/api/drawing-documents/') },
    { name: '/api/step-generation/', present: apiRes.body.includes('/api/step-generation/') },
    { name: 'guest-cnc prompt', present: apiRes.body.includes('Focus on manufacturability for CNC machining') },
    { name: 'guest-sheet-metal prompt', present: apiRes.body.includes('Review for sheet metal manufacturing') },
    { name: 'guest-aerospace prompt', present: apiRes.body.includes('This is aerospace work') },
    { name: 'guest-early-stage prompt', present: apiRes.body.includes('Early design phase') },
  ];
  for (const c of apiChecks) {
    console.log(`  api check: ${c.name} -> ${c.present ? 'FOUND' : 'MISSING'}`);
  }

  // Check cloudPath-bjKe-mvB.js
  const cloudRes = await fetchUrl('https://www.clearhandoff.com/assets/cloudPath-bjKe-mvB.js');
  console.log(`cloudPath-bjKe-mvB.js loaded: ${cloudRes.body.length} bytes`);
  console.log('cloudPath content preview:');
  console.log(cloudRes.body);

  // Check datumPicks-BJFBBy8j.js
  const datumRes = await fetchUrl('https://www.clearhandoff.com/assets/datumPicks-BJFBBy8j.js');
  console.log(`datumPicks-BJFBBy8j.js loaded: ${datumRes.body.length} bytes`);
  const datumChecks = [
    { name: 'face- identifier', present: datumRes.body.includes('face-') },
    { name: 'x-datum-guess', present: datumRes.body.includes('x-datum-guess') },
    { name: 'x-datum-faces', present: datumRes.body.includes('x-datum-faces') }
  ];
  for (const c of datumChecks) {
    console.log(`  datum check: ${c.name} -> ${c.present ? 'FOUND' : 'MISSING'}`);
  }
}

async function verifyLiveEndpoints() {
  console.log('\n=== 3. VERIFYING LIVE PUBLIC API ENDPOINTS ===');
  
  // Test POST /api/auth/check-email/
  try {
    const postData = JSON.stringify({ email: 'info@clearhandoff.com' });
    const res = await fetchUrl('https://www.clearhandoff.com/api/auth/check-email/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Content-Length': Buffer.byteLength(postData),
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
      },
      body: postData
    });
    console.log(`POST /api/auth/check-email/ -> HTTP ${res.statusCode}`);
    console.log(`Response body: ${res.body}`);
  } catch (err) {
    console.log(`POST /api/auth/check-email/ error: ${err.message}`);
  }

  // Test GET /api/auth/countries/
  try {
    const res = await fetchUrl('https://www.clearhandoff.com/api/auth/countries/', {
      method: 'GET',
      headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)' }
    });
    console.log(`GET /api/auth/countries/ -> HTTP ${res.statusCode}`);
    console.log(`Response body snippet: ${res.body.slice(0, 150)}`);
  } catch (err) {
    console.log(`GET /api/auth/countries/ error: ${err.message}`);
  }
}

async function run() {
  await verifyAssets();
  await verifyKeyAssetContents();
  await verifyLiveEndpoints();
}

run().catch(console.error);
