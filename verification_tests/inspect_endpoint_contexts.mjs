import https from 'https';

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

  const targets = ['/mating-checks/', '/drawing-documents/', '/step-generation/', '/ai-review/', '/internal/evals/'];
  for (const t of targets) {
    const idx = code.indexOf(t);
    if (idx !== -1) {
      const start = Math.max(0, idx - 150);
      const end = Math.min(code.length, idx + 150);
      console.log(`\nContext around "${t}":`);
      console.log(code.slice(start, end));
    } else {
      console.log(`\nNot found: ${t}`);
    }
  }
}

run().catch(console.error);
