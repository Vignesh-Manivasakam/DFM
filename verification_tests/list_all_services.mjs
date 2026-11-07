import https from 'https';

https.get('https://www.clearhandoff.com/assets/api-W--NM2cO.js', res => {
  let data = '';
  res.on('data', c => data += c);
  res.on('end', () => {
    const services = [
      'o', 's', 'l', 'd', 'm', 'h',
      '_', 'y', 'b', 'S', 'C', 'w',
      'T', 'E', 'D', 'O', 'k', 'j',
      'M', 'P', 'F', 'I', 'R', 'z',
      'W', 'G', 'K', 'q', 'Y', 'Z',
      'Q', '$', 'te'
    ];
    for (const name of services) {
      const re = new RegExp(`(?:var|let|const)?\\s*${name}\\s*=\\s*\\{([^}]+(?:\\{[^}]*\\}[^}]*)*)\\}`, 'g');
      const m = re.exec(data);
      if (m) {
        const body = m[1];
        // extract method names
        const methods = [...body.matchAll(/([a-zA-Z0-9_$]+)\s*:\s*(?:\([^)]*\)|[a-zA-Z0-9_$]+)\s*=>/g)].map(x => x[1]);
        console.log(`Service ${name}: methods=[${methods.join(', ')}]`);
      } else {
        console.log(`Service ${name}: declaration not matched cleanly`);
      }
    }
  });
});
