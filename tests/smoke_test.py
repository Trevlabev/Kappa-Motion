from playwright.sync_api import sync_playwright
from pathlib import Path
import json, trimesh, os, subprocess
from PIL import Image
base=Path(__file__).resolve().parents[1]
trimesh.creation.icosphere(subdivisions=1).export('/tmp/kappa_test.glb')
Image.new('RGBA',(160,100),(250,100,20,255)).save('/tmp/kappa_test.png')
with sync_playwright() as p:
 b=p.chromium.launch(**({'executable_path':os.environ.get('CHROMIUM_PATH','/usr/bin/chromium')} if Path(os.environ.get('CHROMIUM_PATH','/usr/bin/chromium')).exists() else {}),headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
 errors=[];page.on('pageerror',lambda e:(errors.append(str(e)),print('PAGE ERROR',e,flush=True)))
 page.on('dialog',lambda d:d.accept())
 page.set_content(base.joinpath('index.html').read_text());page.wait_for_function('window.KappaMotion!==undefined',timeout=3000);page.wait_for_timeout(500)
 assert page.evaluate('KappaMotion.getProject().objects.length')==6
 page.screenshot(path=str(base/'desktop-preview.png'),full_page=True)
 page.evaluate('KappaMotion.renderAt(1.6)');page.wait_for_timeout(200);page.screenshot(path=str(base/'motion-preview.png'),full_page=False)
 assert page.evaluate('KappaMotion.getState(KappaMotion.getProject().objects[0].id,1.6).p[0]') < -1
 page.locator('#play').click();page.wait_for_timeout(300);page.locator('#play').click();assert float(page.locator('#scrub').input_value())>1.6
 page.locator('[data-motion="spin"]').click();assert page.evaluate('KappaMotion.getProject().motions.length')==5
 page.locator('#undo').click();assert page.evaluate('KappaMotion.getProject().motions.length')==4
 page.locator('#redo').click();assert page.evaluate('KappaMotion.getProject().motions.length')==5
 page.locator('#director').click();page.locator('#prompt').fill('Rise then spin while floating');page.locator('#replaceMotions').check();page.locator('#applyDirector').click();assert page.evaluate('KappaMotion.getProject().motions.length')>=2
 with page.expect_download() as d:page.locator('#save').click()
 saved='/tmp/kappa-project.kappamotion';d.value.save_as(saved)
 page.locator('#new').click();assert page.evaluate('KappaMotion.getProject().objects.length')==0
 page.locator('#projectFile').set_input_files(saved);page.wait_for_function('KappaMotion.getProject().objects.length===6')
 page.locator('#file').set_input_files(['/tmp/kappa_test.glb','/tmp/kappa_test.png']);page.wait_for_function('KappaMotion.getProject().objects.length===8');page.wait_for_timeout(300)
 assert page.evaluate('KappaMotion.getProject().objects.slice(-2).map(o=>o.type).join(",")')=='model,image'
 page.locator('#asCard').click();assert page.evaluate('KappaMotion.getProject().objects.at(-1).type')=='card'
 page.locator('#arrange').click();page.locator('[data-arrange="row"]').click();assert page.evaluate('KappaMotion.getProject().objects.at(-1).pos[0]')==.75
 page.locator('#export').click();with_download=page.expect_download()
 with with_download as d:page.locator('#exportPNG').click()
 d.value.save_as('/tmp/kappa-output.png');assert Image.open('/tmp/kappa-output.png').size==(960,540)
 # Video and GIF export regression: verify actual decoded files, not merely a download.
 page.locator('#duration').fill('2');page.locator('#duration').press('Tab')
 original=page.evaluate('KappaMotion.getProject()')
 page.locator('#export').click();page.locator('#videoFormat').select_option('webm');page.locator('#videoSize').select_option('720');page.locator('#videoFPS').select_option('24')
 with page.expect_download(timeout=45000) as d:page.locator('#exportVideo').click()
 video='/tmp/kappa-output.webm';d.value.save_as(video)
 subprocess.run(['ffmpeg','-v','error','-i',video,'-f','null','-'],check=True)
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',video]))
 stream=probe['streams'][0];assert stream['width']==720 and stream['height']==406 and int(stream['nb_read_frames'])>=2,stream
 assert page.locator('#exportDownload').is_visible();page.locator('#closeDialog').click()
 assert page.evaluate('KappaMotion.getProject()')==original
 # MP4 is optional; where supported, verify the downloaded MP4 decodes.
 page.locator('#export').click()
 if page.locator('#videoFormat option[value="mp4"]').is_enabled():
  page.locator('#videoFormat').select_option('mp4');page.locator('#videoSize').select_option('720');page.locator('#videoFPS').select_option('24')
  with page.expect_download(timeout=45000) as d:page.locator('#exportVideo').click()
  assert d.value.suggested_filename.endswith('.mp4')
  d.value.save_as('/tmp/kappa-output.mp4');subprocess.run(['ffmpeg','-v','error','-i','/tmp/kappa-output.mp4','-f','null','-'],check=True)
 page.locator('#closeDialog').click()
 page.locator('#duration').fill('1');page.locator('#duration').press('Tab')
 page.locator('#transparent').check();original=page.evaluate('KappaMotion.getProject()')
 page.locator('#export').click();page.locator('#gifSize').select_option('320');page.locator('#gifFPS').select_option('10')
 with page.expect_download(timeout=45000) as d:page.locator('#exportGIF').click()
 assert d.value.suggested_filename.endswith('.gif');d.value.save_as('/tmp/kappa-output.gif')
 im=Image.open('/tmp/kappa-output.gif');assert im.size==(320,180) and im.n_frames==10 and im.info['loop']==0
 total=0;frames=[]
 for i in range(im.n_frames):
  im.seek(i);total+=im.info['duration'];frames.append(im.convert('RGBA').tobytes())
 assert total==1000 and len(set(frames))>=2,(total,len(set(frames)))
 im.seek(0);assert im.convert('RGBA').getchannel('A').getextrema()[0]==0
 page.locator('#closeDialog').click();assert page.evaluate('KappaMotion.getProject()')==original
 # Cancel and recover without replacing the editable project.
 page.locator('#duration').fill('10');page.locator('#duration').press('Tab');original=page.evaluate('KappaMotion.getProject()')
 page.locator('#export').click();page.locator('#videoFormat').select_option('webm');page.locator('#videoSize').select_option('720');page.locator('#exportVideo').click()
 page.locator('#cancelExport').click();page.wait_for_function("document.getElementById('exportProgress').textContent.includes('cancelled')",timeout=20000)
 page.locator('#closeDialog').click();assert page.evaluate('KappaMotion.getProject()')==original
 page.set_viewport_size({'width':390,'height':844});page.locator('[data-tab="motion"]').click();page.screenshot(path=str(base/'mobile-preview.png'),full_page=True);assert page.locator('#motion').is_visible();assert not page.locator('main').is_visible();page.locator('[data-tab="stage"]').click();assert page.locator('main').is_visible()
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
 print('PASS startup, 3D behavior math, playback, undo/redo, director, save/reopen, GLB+PNG import, PNG export, video decode, animated GIF decode, cancellation, mobile tabs; errors:',errors)
 assert not errors,errors
 b.close()
