"""Generated fixtures only. No private studio assets required."""
import io,json,zipfile,tempfile,threading,functools,sys,os
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from PIL import Image
from playwright.sync_api import sync_playwright
import trimesh
BASE=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(BASE)))
threading.Thread(target=server.serve_forever,daemon=True).start()
with tempfile.TemporaryDirectory() as td, sync_playwright() as p:
 t=Path(td); z=t/'registered.zip'; master=Image.new('RGBA',(120,100)); layers=[]
 with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED) as archive:
  for i,(xy,c) in enumerate([((5,20),(230,80,40,255)),((55,25),(40,190,100,200))]):
   im=Image.new('RGBA',(60,60),c);master.alpha_composite(im,xy);f=io.BytesIO();im.save(f,format='PNG');name=f'layers/{i}.png';archive.writestr(name,f.getvalue());layers.append(dict(index=i,name=f'Test group / Part {i}',png=name,x=xy[0],y=xy[1],width=60,height=60,pivot=[xy[0]+30,xy[1]+30],empty=False))
  f=io.BytesIO();master.save(f,format='PNG');archive.writestr('master.png',f.getvalue());archive.writestr('manifest.json',json.dumps(dict(format='inklith.motion-package',version=1,layerOrder='back-to-front',sourceName='Synthetic fixture',artboard={'width':120,'height':100},totalComponents=2,range={'start':1,'end':2},layers=layers)))
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);page=b.new_page(viewport={'width':1440,'height':1000},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
 if '--recovery' in sys.argv:page.goto(f'http://127.0.0.1:{server.server_port}/')
 else:page.set_content((BASE/'index.html').read_text())
 page.wait_for_function('window.KappaMotion!==undefined');page.locator('#file').set_input_files(str(z));page.wait_for_function('KappaMotion.getProject().objects.length===2');assert page.locator('#groupList button').count()==1
 page.locator('#groupList button').click();page.locator('#makeAnchor').click();page.wait_for_function('KappaMotion.getProject().objects.length===3');assert page.evaluate('project.objects.filter(o=>o.parentId).length')==2
 page.locator('[data-motion="spin"]').click();before=page.evaluate('worldMatrix(project.objects[0],0)');after=page.evaluate('worldMatrix(project.objects[0],1.2)');assert before!=after
 if '--recovery' in sys.argv:
  page.wait_for_timeout(1800);page.reload();page.wait_for_function('!document.querySelector("#recover").disabled');page.locator('#recover').click();page.wait_for_function('KappaMotion.getProject().objects.length===3');assert page.evaluate('project.objects.filter(o=>o.parentId).length')==2
 else:
  with page.expect_download() as d:page.locator('#save').click()
  saved=t/'anchor.kappamotion';d.value.save_as(str(saved));page.locator('#new').click();page.locator('#projectFile').set_input_files(str(saved));page.wait_for_function('project.objects.length===3');assert page.evaluate('project.objects.filter(o=>o.parentId).length')==2
 page.locator('[data-obj="'+page.evaluate('project.objects.find(o=>o.type==="anchor").id')+'"]').click();page.locator('#detachAnchor').click();assert page.evaluate('project.objects.filter(o=>o.parentId).length')==0
 bad=t/'bad.zip';bad.write_bytes(b'not a zip');page.locator('#file').set_input_files(str(bad));page.wait_for_function('document.querySelector("#status").textContent.startsWith("Archive rejected")');assert page.evaluate('project.objects.length')==3
 page.locator('#new').click();sc=trimesh.Scene();sc.add_geometry(trimesh.creation.box(),node_name='Box',geom_name='Box');sc.add_geometry(trimesh.creation.icosphere(subdivisions=1),node_name='Sphere',geom_name='Sphere',transform=trimesh.transformations.translation_matrix([1.5,0,0]));glb=t/'fixture.glb';sc.export(glb);page.locator('#file').set_input_files(str(glb));page.wait_for_function('project.objects.length===1');page.locator('#splitMeshes').click();page.wait_for_function('project.objects.length===2');assert page.evaluate('project.objects.every(o=>o.partIndex!==undefined)');assert not errors,errors
 print('PASS ZIP registration, group pivot, anchor matrix, project round-trip, detach, invalid archive atomicity, multi-mesh split; recovery '+('PASS' if '--recovery' in sys.argv else 'NOT RUN'))
 b.close()
server.shutdown()
