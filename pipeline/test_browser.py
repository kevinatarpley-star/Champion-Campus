"""Run with the test server already listening on localhost:8765."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import json
out=Path(__file__).parent/'generated'
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
    results={}
    for mode,viewport,mobile in [('desktop',{'width':1280,'height':720},False),('mobile',{'width':390,'height':844},True)]:
        context=browser.new_context(viewport=viewport,is_mobile=mobile,has_touch=mobile,device_scale_factor=1)
        page=context.new_page()
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto('http://127.0.0.1:8765/',wait_until='networkidle')
        page.wait_for_function("document.body.dataset.ready==='true'",timeout=30000)
        initial=page.evaluate('pipelineInfo.rotation()')
        xyz=page.evaluate('pipelineInfo.position()')
        if mobile:
            cdp=context.new_cdp_session(page)
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':190,'y':430}]})
            cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':275,'y':430}]})
            cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
            box=page.get_by_role('button',name='Forward').bounding_box()
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':box['x']+24,'y':box['y']+24}]})
            page.wait_for_timeout(600)
            cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
        else:
            page.mouse.move(600,360);page.mouse.down();page.mouse.move(740,360,steps=10);page.mouse.up()
            page.keyboard.down('w');page.wait_for_timeout(600);page.keyboard.up('w')
        changed=page.evaluate('pipelineInfo.rotation()')
        walked=page.evaluate('pipelineInfo.position()')
        assert initial!=changed,(mode,initial,changed)
        assert xyz!=walked,(mode,xyz,walked)
        assert not errors,errors
        page.reload(wait_until='networkidle');page.wait_for_function("document.body.dataset.ready==='true'")
        page.screenshot(path=str(out/f'{mode}.png'))
        results[mode]={'mesh_count':page.evaluate('pipelineInfo.meshCount'),'turned':True,'walked':True,'errors':errors}
        context.close()
    browser.close()
print(json.dumps(results))
