// render the letters as a white-on-black PNG at scale S (font units -> px); viewBox x:-100..width+100, y:-1100..400
const {chromium}=require('playwright'); const fs=require('fs');
const G=JSON.parse(fs.readFileSync('glyphs.json')); const S=+process.argv[2]||0.5;
const x0=-100,y0=-1100,W=G.width+200,H=1500;
const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="${W*S}" height="${H*S}" viewBox="${x0} ${y0} ${W} ${H}"><rect x="${x0}" y="${y0}" width="${W}" height="${H}" fill="#000"/><path fill="#fff" d="${G.glyphs.map(g=>g.d).join(' ')}"/></svg>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:Math.ceil(W*S),height:Math.ceil(H*S)}});await p.setContent(`<body style="margin:0">${svg}</body>`);await p.screenshot({path:'fill.png'});await b.close()})();
