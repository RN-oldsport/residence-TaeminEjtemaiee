// آزمون رفتار راهنمای مالک. ورودی docs/index.html و Playwright، خروجی گزارش موفقیت یا خطای قابل تکرار.
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const { pathToFileURL } = require('node:url')
const path = require('node:path')
async function run(){
 const browser = await chromium.launch({executablePath:process.env.BROWSER_PATH,headless:true})
 try {
  const page = await browser.newPage()
  const errors = []
  page.on('pageerror', e=>errors.push(e.message))
  await page.goto(pathToFileURL(path.resolve(__dirname,"../docs/development agent's docs/index.html")).href)
  assert.equal(await page.locator('nav button').count(),8)
  for(const width of [1280,390]){
   await page.setViewportSize({width,height:820})
   await page.fill('#q','')
   for(const button of await page.locator('nav button').all()){
    await button.click()
    assert.equal(await page.textContent('article h2'),await button.textContent())
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false)
   }
   await page.fill('#q','quote')
   assert.equal(await page.inputValue('#table'),'quote')
   assert.match(await page.textContent('#impact'),/benefit_split/)
   await page.fill('#q','نظافت')
   assert.match(await page.textContent('article'),/نظافت/)
   await page.fill('#q','zzzzzzz')
   assert.equal(await page.locator('nav button').count(),0)
  }
  assert.deepEqual(errors,[])
  console.log('PASS desktop and mobile, eight cards, lookup and dependencies')
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
