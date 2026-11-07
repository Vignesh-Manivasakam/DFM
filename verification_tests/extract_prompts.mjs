import https from 'https';

https.get('https://www.clearhandoff.com/assets/api-W--NM2cO.js', res => {
  let data = '';
  res.on('data', c => data += c);
  res.on('end', () => {
    const idx = data.indexOf('guest-cnc');
    if (idx !== -1) {
      console.log('--- FOUND guest-cnc IN BUNDLE ---');
      const start = Math.max(0, idx - 50);
      const end = Math.min(data.length, idx + 2500);
      console.log(data.slice(start, end));
    } else {
      console.log('guest-cnc not found');
    }
  });
});
