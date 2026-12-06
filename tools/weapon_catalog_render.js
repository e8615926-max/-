const fs = require('fs');
module.exports = async (p, ev) => {
  await p.addScriptTag({ path: __dirname + '/wbuild.js' });
  const url = await ev(() => window.__wchart());
  fs.writeFileSync(process.env.OUT || '/home/user/-/previews/weapons_catalog.png', Buffer.from(url.split(',')[1], 'base64'));
};
