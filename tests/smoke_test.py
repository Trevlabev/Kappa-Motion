from playwright.sync_api import sync_playwright
from pathlib import Path
import json, trimesh, os, subprocess, io, zipfile
from PIL import Image
base=Path(__file__).resolve().parents[1]
trimesh.creation.icosphere(subdivisions=1).export('/tmp/kappa_test.glb')
Image.new('RGBA',(160,100),(250,100,20,255)).save('/tmp/kappa_test.png')
with sync_playwright() as p:
 b=p.chromium.launch(**({'executable_path':os.environ.get('CHROMIUM_PATH','/usr/bin/chromium')} if Path(os.environ.get('CHROMIUM_PATH','/usr/bin/chromium')).exists() else {}),headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
 errors=[];page.on('pageerror',lambda e:(errors.append(str(e)),print('PAGE ERROR',e,flush=True)))
 page.on('dialog',lambda d:d.accept())
 page.route('https://motion.test/',lambda route:route.fulfill(body=base.joinpath('index.html').read_text(),content_type='text/html'));page.goto('https://motion.test/');page.wait_for_function('window.KappaMotion!==undefined',timeout=3000);page.wait_for_timeout(500)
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
 # Always verify the actual MP4 muxer with real AVC data from FFmpeg, even
 # if the browser lacks a WebCodecs AVC encoder.
 fixture='/tmp/kappa-avc-fixture.mp4'
 subprocess.run(['ffmpeg','-y','-v','error','-f','lavfi','-i','testsrc2=size=160x90:rate=24','-frames:v','24','-c:v','libx264','-profile:v','baseline','-bf','0','-pix_fmt','yuv420p',fixture],check=True)
 raw=Path(fixture).read_bytes();pos=raw.index(b'avcC');size=int.from_bytes(raw[pos-4:pos],'big');config=list(raw[pos+4:pos-4+size])
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_packets','-select_streams','v:0','-of','json',fixture]))
 samples=[{'data':list(raw[int(p['pos']):int(p['pos'])+int(p['size'])]),'timestamp':round(i*1000000/24),'key':'K' in p['flags']} for i,p in enumerate(probe['packets'])]
 output=page.evaluate("async ([samples,config])=>Array.from(new Uint8Array(await makeMP4(samples.map(s=>({...s,data:Uint8Array.from(s.data)})),Uint8Array.from(config),160,90,24).arrayBuffer()))",[samples,config])
 muxed='/tmp/kappa-muxed.mp4';Path(muxed).write_bytes(bytes(output))
 subprocess.run(['ffmpeg','-v','error','-i',muxed,'-f','null','-'],check=True)
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',muxed]))
 stream=probe['streams'][0];assert stream['codec_name']=='h264' and stream['nb_read_frames']=='24' and stream['avg_frame_rate']=='24/1' and abs(float(stream['duration'])-1)<.001,stream
 assert bytes(output).index(b'moov')<bytes(output).index(b'mdat')
 # Exercise production H.264 with a timeline subrange where the actual
 # selected codec is supported, not merely where the API exists.
 page.locator('#export').click()
 if page.evaluate('getAVCConfig(720,406,24,1)'):
  page.locator('#videoFormat').select_option('mp4');page.locator('#videoSize').select_option('720');page.locator('#videoFPS').select_option('24')
  page.locator('#exportStart').fill('0.25');page.locator('#exportEnd').fill('1.25')
  with page.expect_download(timeout=90000) as d:page.locator('#exportVideo').click()
  assert d.value.suggested_filename.endswith('.mp4')
  video='/tmp/kappa-production.mp4';d.value.save_as(video);subprocess.run(['ffmpeg','-v','error','-i',video,'-f','null','-'],check=True)
  probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',video]));stream=probe['streams'][0]
  assert stream['codec_name']=='h264' and stream['nb_read_frames']=='24' and stream['avg_frame_rate']=='24/1' and abs(float(stream['duration'])-1)<.001,stream
  print('PASS production WebCodecs AVC, exact frame count, duration and decode',flush=True)
 else: print('SKIP production WebCodecs AVC: encoder unavailable; independent AVC mux decode passed',flush=True)
 page.locator('#closeDialog').click()
 # Compatibility MP4 remains optional.
 page.locator('#export').click()
 if page.locator('#videoFormat option[value="native-mp4"]').is_enabled():
  page.locator('#videoFormat').select_option('native-mp4');page.locator('#videoSize').select_option('720');page.locator('#videoFPS').select_option('24')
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
 # Fixed-palette, play-once, trimmed GIF alternative.
 page.locator('#export').click();page.locator('#gifSize').select_option('320');page.locator('#gifFPS').select_option('10');page.locator('#gifPalette').select_option('fixed');page.locator('#gifLoop').uncheck()
 page.locator('#exportStart').fill('0.2');page.locator('#exportEnd').fill('0.7')
 with page.expect_download(timeout=45000) as d:page.locator('#exportGIF').click()
 d.value.save_as('/tmp/kappa-trimmed.gif');im=Image.open('/tmp/kappa-trimmed.gif')
 assert im.n_frames==5 and 'loop' not in im.info
 total=0
 for i in range(im.n_frames):im.seek(i);total+=im.info['duration']
 assert total==500,total
 page.locator('#closeDialog').click()
 # Production presets, alternate aspect, and lossless PNG sequence.
 page.locator('#transparent').uncheck();original=page.evaluate('KappaMotion.getProject()')
 page.locator('#export').click();page.locator('#exportPreset').select_option('vertical')
 assert page.locator('#exportAspect').input_value()=='9:16' and page.locator('#videoSize').input_value()=='1920'
 page.locator('#exportPreset').select_option('composite')
 assert page.locator('#exportAlpha').input_value()=='transparent' and page.locator('#seqFPS').input_value()=='24'
 page.locator('#exportAspect').select_option('9:16');page.locator('#seqSize').select_option('480');page.locator('#seqFPS').select_option('12')
 page.locator('#exportStart').fill('0.25');page.locator('#exportEnd').fill('0.75')
 with page.expect_download(timeout=90000) as d:page.locator('#exportSequence').click()
 assert d.value.suggested_filename.endswith('-png-sequence.zip')
 archive='/tmp/kappa-sequence.zip';d.value.save_as(archive)
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None
  manifest=json.loads(z.read('manifest.json'));assert manifest['schema']=='greenkappa.motion.png-sequence.v1'
  assert (manifest['width'],manifest['height'],manifest['frameRate'],manifest['frameCount'])==(270,480,12,6),manifest
  assert manifest['sourceStartSeconds']==.25 and manifest['sourceEndSeconds']==.75 and manifest['outputDurationSeconds']==.5
  assert manifest['alpha'].startswith('RGBA') and manifest['aspect']=='9:16'
  expected=['frames/frame_%06d.png'%i for i in range(1,7)]
  assert sorted(z.namelist())==sorted(expected+['manifest.json','README.txt'])
  pixels=[]
  for i,entry in enumerate(manifest['frames']):
   assert entry['file']==expected[i] and entry['index']==i+1 and abs(entry['sourceTimeSeconds']-(.25+i/12))<1e-8
   im=Image.open(io.BytesIO(z.read(entry['file'])));im.load();assert im.size==(270,480)
   rgba=im.convert('RGBA');lo,hi=rgba.getchannel('A').getextrema();assert lo==0 and hi>0,(lo,hi)
   pixels.append(rgba.tobytes())
  assert len(set(pixels))>=2
 page.locator('#closeDialog').click();assert page.evaluate('KappaMotion.getProject()')==original
 # Pixel diagnostic ignores hidden RGB and reports endpoint differences.
 assert page.evaluate("frameDifference(Uint8Array.of(255,0,0,0),Uint8Array.of(0,255,0,0))")=={'mean':0,'changed':0}
 assert page.evaluate("frameDifference(Uint8Array.of(0,0,0,0),Uint8Array.of(255,0,0,255))")=={'mean':100,'changed':100}
 page.locator('#export').click();page.locator('#analyzeLoop').click()
 page.wait_for_function("document.getElementById('exportProgress').textContent.includes('wrap-step mean')",timeout=30000)
 assert 'Endpoint mean difference' in page.locator('#exportProgress').inner_text()
 page.locator('#closeDialog').click();assert page.evaluate('KappaMotion.getProject()')==original
 print('PASS PNG ZIP CRC, numbered RGBA frames, exact manifest timing, portrait preset, loop diagnostic and project recovery',flush=True)
 # Cancel and recover without replacing the editable project.
 page.locator('#duration').fill('10');page.locator('#duration').press('Tab');original=page.evaluate('KappaMotion.getProject()')
 page.locator('#export').click();page.locator('#videoFormat').select_option('webm');page.locator('#videoSize').select_option('720');page.locator('#exportVideo').click()
 page.locator('#cancelExport').click();page.wait_for_function("document.getElementById('exportProgress').textContent.includes('cancelled')",timeout=20000)
 page.locator('#closeDialog').click();assert page.evaluate('KappaMotion.getProject()')==original
 page.set_viewport_size({'width':390,'height':844});page.locator('[data-tab="motion"]').click();page.screenshot(path=str(base/'mobile-preview.png'),full_page=True);assert page.locator('#motion').is_visible();assert not page.locator('main').is_visible();page.locator('[data-tab="stage"]').click();assert page.locator('main').is_visible()
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
 print('PASS startup, 3D behavior math, playback, undo/redo, director, save/reopen, GLB+PNG import, PNG export, video decode, fast-start MP4 mux decode, adaptive and trimmed GIF decode, PNG sequence archive, presets, loop diagnostics, cancellation, mobile tabs; errors:',errors)
 assert not errors,errors
 b.close()
