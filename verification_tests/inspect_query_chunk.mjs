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
  const queryCode = await fetchUrl('https://www.clearhandoff.com/assets/query-CCyoJZ7b.js');
  console.log('query-CCyoJZ7b.js length:', queryCode.length);
  
  // Search for baseURL or axios.create
  const axiosCreate = queryCode.match(/axios\.create\s*\(\s*\{[^}]*\}\s*\)/g) || queryCode.match(/baseURL\s*:\s*['"`][^'"`]+['"`]/g);
  console.log('baseURL matches:', axiosCreate);

  // Search for /api in query-CCyoJZ7b.js
  const stringRegex = /(["'`])((?:\\.|[^\\])*?)\1/g;
  let match;
  const urls = [];
  while ((match = stringRegex.exec(queryCode)) !== null) {
    if (match[2].includes('api')) {
      urls.push(match[2]);
    }
  }
  console.log('String matches containing api:', urls);
}

run().catch(console.error);
