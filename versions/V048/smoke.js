const {chromium}=require("playwright"),assert=require("assert"),path=require("path");
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME||"/usr/bin/chromium",args:["--no-sandbox"]});
 try{
 const p=await browser.newPage({viewport:{width:1120,height:850}});
 p.on("pageerror",e=>{throw e});
 await p.goto(require('url').pathToFileURL(path.resolve("Shape_Decision_Lab_V48.html")).href);
 assert.equal(await p.textContent("#cost"),"4");
 await p.screenshot({path:"preview.png"});
 for(let width of [1120,375]){
 await p.setViewportSize({width,height:820});
 for(let [j,c] of [5,4,4,16].entries()){
 await p.locator("nav button").nth(j).click();
 assert.equal(await p.textContent("#cost"),String(c));
 await p.click("#compare");
 assert.equal(await p.locator("td:nth-child(2)").count(),3);
 assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 for(let k=0;k<8&&await p.isVisible("#zero");k++)await p.click(k%2?"#one":"#zero");
 assert(!(await p.isVisible("#zero")));await p.click("#reset");
 }}
 const event=p.waitForEvent('download');await p.click('#save');await (await event).saveAs("export.json");
 await p.fill("#text","0111");await p.click("#run");assert(await p.textContent("#err"));
 await p.selectOption("#kind","expr");await p.fill("#w","2 3");await p.fill("#text","a & !a");await p.click("#run");assert.equal(await p.textContent("#cost"),"0");
 console.log("passed");
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
