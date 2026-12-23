import csv,io,base64,html,sys
from pathlib import Path
from itertools import groupby
from PIL import Image
out,stage=map(Path,sys.argv[1:3])
rows=list(csv.DictReader(open(out,encoding='utf-8-sig')))
esc=html.escape
page=['''<!doctype html><html lang="uk"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>DDM • Касети</title><style>
*{box-sizing:border-box}body{margin:0 auto;background:#171b1e;color:#f5ebd1;font:16px/1.5 system-ui;max-width:1200px;padding:28px}h1{font-size:clamp(25px,4vw,44px);margin:0;letter-spacing:-.04em}header{background:#171b1ef5;position:sticky;top:0;padding:12px 0 18px;display:flex;gap:16px;align-items:center;z-index:2}input{background:#f4ecd8;border:none;border-radius:5px;padding:12px 14px;flex:1;min-width:0;font:inherit}main{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(330px,100%),1fr));align-items:start;gap:20px}article{background:#24292c;padding:18px;border-radius:10px;border:1px solid #393c3e}img{width:100%;border-radius:10px}summary{cursor:pointer;color:#ff9866;font-weight:650;font-size:18px}code{display:block;color:#b5cfd2;user-select:all;font-size:13px;margin:10px 0}section{border-top:1px solid #414443;padding:8px 0;display:grid;grid-template-columns:55px 1fr;font-size:14px}time{font-variant-numeric:tabular-nums;color:#b5cfd2}small{display:block;color:#c6bfae}strong{color:#ff9866;letter-spacing:.1em}details{margin-top:14px}
</style><strong>DDM &nbsp; / &nbsp; 1.0.0</strong>''']
page.append('<h1>'+esc(sys.argv[3])+'</h1><header><input type="search" aria-label="Пошук" placeholder="Пісня, виконавець, альбом або клас"><span></span></header><main>')
for name,songs in groupby(rows,key=lambda r:r['class']):
 songs=list(songs)
 im=Image.open(stage/(name+'_co.png')).crop((4,0,608,397))
 buf=io.BytesIO();im.save(buf,'PNG')
 page.append('<article><img alt="" src="data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()+'"><details><summary>'+esc(songs[0]['cassette'])+'</summary><code>'+esc(name)+'</code>')
 for r in songs:page.append('<section><time>'+r['start']+'</time><div>'+esc(r['title'])+'<small>'+esc(r['artist'])+' · '+str(round(float(r['seconds'])))+' с</small></div></section>')
 page.append('</details></article>')
page.append('''</main><script>
const input=document.querySelector('input'), norm=s=>s.toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g,"").replaceAll("ß","ss")
function filter(){
 const q=norm(input.value.trim());let count=0,total=0
 for(const a of document.querySelectorAll('article')){
 let n=0;const all=norm(a.querySelector('summary').textContent+" "+a.querySelector('code').textContent).includes(q)
 for(const s of a.querySelectorAll('section')){s.hidden=!(all||norm(s.textContent).includes(q));s.style.display=s.hidden?'none':'grid';if(!s.hidden)n++}
 a.hidden=!n;a.querySelector('details').open=!!q;if(n)count++;total+=n
 }
 document.querySelector('span').textContent=count+' кас. / '+total+' піс.'
}
input.oninput=filter;filter()
</script></html>''')
out.with_suffix('.html').write_text(''.join(page),encoding='utf8')
