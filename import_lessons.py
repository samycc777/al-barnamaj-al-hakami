import subprocess as sp, re, concurrent.futures as cf
from pathlib import Path
page=Path('index.html')
html=page.read_text()
jobs=[]
for i,article in enumerate(html.split('<article ')[1:5],1):
 for j,url in enumerate(re.findall('value="(https://al-badr.net/download/[^"]+mp3)"',article),1):
  jobs.append((url,f'audio/{i}-{j}.mp3'))
assert len(jobs)==33
Path('audio').mkdir(exist_ok=True)
jobs.append(('https://archive.org/download/a1035n/a1035n.pdf','books/juhd.pdf'))
for n in range(1,7):
 name=f'0{n}-{4281+n}.pdf'
 jobs.append(('https://archive.org/download/FP4282/'+name,'books/'+name))
def fetch(job):
 url,name=job
 temp=Path(name+'.part')
 try:
  sp.run(['curl','-fsSL','--max-time','65','--retry','1',url,'-o',str(temp)],check=True)
  if name.endswith('mp3'):
   sp.run(['ffmpeg','-v','error','-i',str(temp),'-vn','-ac','1','-ar','22050','-b:a','40k',name],check=True)
  else:
   with temp.open('rb') as f: assert f.read(5)==b'%PDF-'
   assert temp.stat().st_size<95000000
   temp.rename(name)
  assert Path(name).stat().st_size>50000
  print(name,flush=True)
  return job
 except Exception:
  Path(name).unlink(missing_ok=True)
 finally: temp.unlink(missing_ok=True)
with cf.ThreadPoolExecutor(6) as pool:
 for result in pool.map(fetch,jobs):
  if result:html=html.replace(*result)
volumes=[f'<a href="{name}">المجلد {n}</a>' for (_,name),n in zip(jobs[-6:],['١','٢','٣','٤','٥','٦ و٧']) if Path(name).exists()]
if volumes:
 html=html.replace('<a href="https://waqfeya',' '.join(volumes)+' <a class="source" href="https://waqfeya')
page.write_text(html)
