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
  const configCode = await fetchUrl('https://www.clearhandoff.com/assets/config-DGuWlkJl.js');
  console.log('config-DGuWlkJl.js length:', configCode.length);
  console.log('config content:\n', configCode);

  const apiCode = await fetchUrl('https://www.clearhandoff.com/assets/api-W--NM2cO.js');
  // How is axios or the http client created in api-W--NM2cO.js?
  console.log('First 1000 chars of api-W--NM2cO.js:');
  console.log(apiCode.slice(0, 1000));
}

run().catch(console.error);
