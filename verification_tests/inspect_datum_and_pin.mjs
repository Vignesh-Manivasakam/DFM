import https from 'https';

function fetch(url) {
  return new Promise((resolve, reject) => {
    https.get(url, res => {
      let d = '';
      res.on('data', c => d += c);
      res.on('end', () => resolve(d));
      res.on('error', reject);
    });
  });
}

async function run() {
  const pin = await fetch('https://www.clearhandoff.com/assets/pinStyle-IbkyJY8v.js');
  console.log('--- pinStyle-IbkyJY8v.js ---');
  console.log(pin);

  const datum = await fetch('https://www.clearhandoff.com/assets/datumPicks-BJFBBy8j.js');
  console.log('\n--- datumPicks-BJFBBy8j.js ---');
  console.log(datum);
}

run().catch(console.error);
