import https from 'https';
import fs from 'fs';

function fetchUrl(url) {
  return new Promise((resolve, reject) => {
    https.get(url, (res) => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => resolve(data));
      res.on('error', reject);
    });
  });
}

async function run() {
  const code = await fetchUrl('https://www.clearhandoff.com/assets/api-W--NM2cO.js');
  console.log('Total length of api-W--NM2cO.js:', code.length);

  // Look for all string literals
  const stringRegex = /(["'`])((?:\\.|[^\\])*?)\1/g;
  let match;
  const urlMatches = new Set();
  const allEndpoints = [];

  while ((match = stringRegex.exec(code)) !== null) {
    const str = match[2];
    if (str.includes('/') && (str.includes('auth') || str.includes('drawing') || str.includes('mating') || str.includes('api') || str.includes('version') || str.includes('step') || str.includes('eval') || str.includes('user'))) {
      urlMatches.add(str);
    }
  }

  console.log('Extracted paths/endpoints:');
  console.log([...urlMatches].sort());

  // Also check if axios or baseURL is defined in this chunk or imported from another chunk
  console.log('\nImport statements:');
  const imports = code.match(/import\s*\{?[^;]*\}?\s*from\s*['"][^'"]*['"]/g);
  console.log(imports);

  // Also search for objects like o, _, S, C, q, Q, W, G, K as claimed in report
  console.log('\nSearching for exported objects/functions:');
  const exportMatch = code.match(/export\s*\{[^}]*\}/);
  if (exportMatch) {
    console.log(exportMatch[0]);
  }
}

run().catch(console.error);
