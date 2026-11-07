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

  const servicesToCheck = ['o', '_', 'S', 'C', 'q', 'Q', 'W', 'G', 'K', 'U'];
  for (const s of servicesToCheck) {
    const regex = new RegExp(`var\\s+${s}\\s*=\\s*\\{([\\s\\S]*?)\\};`, 'g');
    const match = regex.exec(code);
    if (match) {
      console.log(`\n--- SERVICE '${s}' (first 300 chars) ---`);
      console.log(match[0].slice(0, 300) + '...');
    } else {
      console.log(`Service '${s}' not directly matched via var ${s} = {...}`);
    }
  }

  // Let's also check review profile prompts
  console.log('\n--- REVIEW PROFILE PROMPTS CHECK ---');
  const prompts = [
    'Focus on manufacturability for CNC machining',
    'Review for sheet metal manufacturing',
    'This is aerospace work',
    'Early design phase'
  ];
  for (const p of prompts) {
    console.log(`Prompt contains "${p.slice(0, 25)}...": ${code.includes(p)}`);
  }
}

run().catch(console.error);
