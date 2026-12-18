const { chromium } = require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:960,height:540},deviceScaleFactor:1});
await p.goto('file://' + require('path').resolve(__dirname, 'demo-source.html') + '');await p.waitForTimeout(800);
const fps=10,dur=17.5;for(let i=0;i<fps*dur;i++){await p.evaluate(t=>show(t),i/fps);await p.screenshot({path:`frames/f${String(i).padStart(4,'0')}.png`});}
await b.close();})();
