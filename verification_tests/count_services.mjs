import https from 'https';

https.get('https://www.clearhandoff.com/assets/api-W--NM2cO.js', res => {
  let data = '';
  res.on('data', c => data += c);
  res.on('end', () => {
    // Find all service objects
    const re = /([a-zA-Z0-9_$]+)\s*=\s*\{([a-zA-Z0-9_$]+:\s*\(|list:|get:|create:|trigger:|rerun:)/g;
    let match;
    const services = new Set();
    while ((match = re.exec(data)) !== null) {
      services.add(match[1]);
    }
    console.log('Detected service object identifiers:', [...services]);
    console.log('Count:', services.size);
  });
});
