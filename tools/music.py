import sys,os,subprocess as sp,hashlib,json,re,math,concurrent.futures as cf
from pathlib import Path
root,ff,cache=map(Path,sys.argv[1:4])
cache.mkdir(parents=True,exist_ok=True)
def run(args):
 return sp.run(list(map(str,args)),capture_output=True,encoding='utf8',errors='replace')
def analyze(p):
 h=hashlib.sha256(p.read_bytes()).hexdigest()
 f=cache/(h+'.json')
 original=p
 b=p.read_bytes()[:65536]
 pos=b.find(b'RIFF')
 if b.startswith(b'ID3') and pos>0 and b[pos+8:pos+12]==b'WAVE':
  p=cache/(h+'.wav')
  if not p.exists():p.write_bytes(original.read_bytes()[pos:])
 if not f.exists() or (p!=original and json.loads(f.read_bytes())['status']):
  r=run([ff/'ffprobe.exe','-v','error','-select_streams','a:0','-show_entries','stream=codec_name,channels,sample_rate,duration:format=duration,format_name:format_tags','-of','json',p])
  a=json.loads(r.stdout)
  r=run([ff/'ffmpeg.exe','-nostdin','-hide_banner','-nostats','-threads','1','-i',p,'-map','0:a:0','-filter_threads','1','-af','aformat=sample_rates=44100:channel_layouts=stereo,ebur128=peak=sample:framelog=verbose','-f','hash','-hash','sha256','-'])
  log=r.stderr.split('Summary:')[-1]
  a.update(pcm=r.stdout.strip(),log=r.stderr[-1600:],status=r.returncode)
  if not r.returncode and r.stdout:
   a.update(lufs=float(re.search(r'I:\s*(\S+)',log)[1]),peak=float(re.search(r'Peak:\s*(\S+)',log)[1]))
  f.write_text(json.dumps(a),encoding='utf8')
 return dict(json.loads(f.read_text(encoding='utf8')),path=str(original.relative_to(root)),repair=p!=original,hash=h,size=original.stat().st_size)
def scan():
 files=sorted(p for p in root.rglob('*') if p.suffix.lower() in '.mp3 .mpeg .mpg .ogg .m4a .wav .flac .aac .opus .mp4 .wma .webm .aif .aiff'.split())
 with cf.ThreadPoolExecutor(8) as pool:
  rows=list(pool.map(analyze,files))
 (cache/'scan.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')
 return rows
if __name__=='__main__' and len(sys.argv)==4:print(len(scan()))



from collections import defaultdict
def number(s):
 m=re.search(r'\d+',str(s))
 return int(m[0]) if m else 999
def catalog(rows,limit):
 groups=defaultdict(list)
 for i in rows:
  if i['status'] or not i['pcm']:raise ValueError(i['path'])
  p=Path(i['path']);d=p.parts[0];stem=p.stem
  t={k.lower():str(v).strip() for k,v in i['format'].get('tags',{}).items()}
  artist=t.get('artist','').replace('Die �rzte','Die Ärzte').replace('Die Schr ders','Die Schröders').replace('T�rkenj�ger','Türkenjäger')
  album=t.get('album','');title=t.get('title','')
  if not title or '�' in title or re.match(r'track\s*\d+',title,re.I):title=re.sub(r'^\d{1,2}[. _-]+','',stem)
  disc=number(t.get('disc',1));track=number(t.get('track',re.match(r'^\d{1,2}(?!\d)',stem)[0] if re.match(r'^\d{1,2}(?!\d)',stem) else ''))
  band=''
  if d=='Ärzte Alben':
   artist='Farin Urlaub' if 'Farin Urlaub' in p.parts else 'Die Ärzte'
   album=album or ('Endlich Urlaub' if artist=='Farin Urlaub' else p.parts[1] if len(p.parts)>2 else 'Singles')
   title=re.sub('^Die _rzte - ','',title,flags=re.I)
   if len(p.parts)>3:disc=2 if re.search(r'II$|2\)?$',p.parent.name) else 1
   if p.parent.name=='Sprüche II':disc=3
  elif d=='Böse Onkelz':
   artist='Böhse Onkelz'
   if len(p.parts)>3:album='20 Jahre – Live in Frankfurt';disc=number(p.parent.name)
   if len(p.parts)>3:
    track=int(stem[:2]) if stem[:2].isdigit() else 999
    title=re.sub(r'^\d+\.\s*','',title)
   title=re.sub(r'^Böhse Onkelz[ _-]+','',title)
  elif d=='Die Toten Hosen':
   artist='Die Roten Rosen' if stem.startswith('Die Roten Rosen') else d
   album=album or 'Singles'
  elif d=='Elmer Brand - Der Kanzler singt':artist,album='Elmer Brandt','Der Kanzler singt';title=re.sub(r'^Elmer Brandt? - *','',title)
  elif d=='Die Besoffskies':band=d;artist=artist or d;album='Sammlung'
  elif d=='fun cass':
   band='Fun Cassette';album='Mix'
   if ' - ' in stem and not artist:artist,title=stem.split(' - ',1)
   if stem.startswith('Die Lustigen Zillertaler   '):artist,title=stem.split('   ')
   if artist=='Wer nichts gelernt hat':artist='';title=stem
   if artist.lower()=='die lustigen zillertaler':artist='Die Lustigen Zillertaler'
  artist=artist or (d if not band and len(p.parts)>1 else 'Unbekannt')
  album=album or (p.parent.name if p.parent.name else 'Singles')
  title=re.sub('^'+re.escape(artist)+r'\s*[-_]\s*','',title,flags=re.I).strip() or stem
  if title.count('(')>title.count(')'):
   candidate=re.sub(r'^\d{1,2}[. _-]+','',stem)
   if candidate.casefold().startswith(title.casefold()):title=candidate
   title+=')'*max(0,title.count('(')-title.count(')'))
  i.update(artist=artist,album=album,title=title,order=[disc,track,stem.casefold()],seconds=float(i['format']['duration']),gain=round(min(-17-i['lufs'],-2.5-i['peak']),2))
  groups[band or t.get('album_artist') or artist,album].append(i)
 tapes=[]
 for (band,album),songs in sorted(groups.items()):
  parts=[[]];total=0
  for song in sorted(songs,key=lambda i:i['order']):
   if total+song['seconds']>limit and parts[-1]:parts.append([]);total=0
   parts[-1].append(song);total+=song['seconds']
  for n,part in enumerate(parts,1):
   name=band+(' — '+album if band!='Fun Cassette' else '')+(f' Vol. {n}' if len(parts)>1 or band=="Fun Cassette" else '')
   tapes.append(dict(name=name,band=band,album=album,songs=part))
 return tapes
def encode(tape):
 songs=tape['songs']
 key=hashlib.sha256(str(['v2']+[(s['hash'],s['gain']) for s in songs]).encode()).hexdigest()
 out=cache/(key+'.ogg');info=out.with_suffix('.result')
 if info.exists() and out.exists():
  data=json.loads(info.read_bytes())
  if data['digest']==hashlib.sha256(out.read_bytes()).hexdigest():return dict(tape,**data)
 final=out
 out=cache/(key+f'.{os.getpid()}.partial.ogg')
 for attempt in range(4):
  args=[ff/'ffmpeg.exe','-nostdin','-loglevel','error','-y','-f','f32le','-ar','44100','-ac','2','-i','pipe:0','-c:a','libvorbis','-q:a','0',out]
  proc=sp.Popen(list(map(str,args)),stdin=sp.PIPE)
  samples=[];warnings=[]
  try:
   for i in songs:
    src=cache/(i['hash']+'.wav') if i['repair'] else root/i['path']
    r=sp.run([ff/'ffmpeg.exe','-nostdin','-v','error','-threads','1','-i',src,'-map','0:a:0','-filter_threads','1','-af',f"aresample=44100,aformat=channel_layouts=stereo,volume={i['gain']-attempt*1.5}dB",'-f','f32le','-'],capture_output=True)
    if r.returncode or not r.stdout:raise ValueError(src)
    samples.append(len(r.stdout)//8)
    if r.stderr:warnings.append(i['path'])
    proc.stdin.write(r.stdout)
  finally:
   proc.stdin.close();code=proc.wait()
  if code:raise ValueError(out)
  r=run([ff/'ffmpeg.exe','-nostdin','-hide_banner','-nostats','-xerror','-i',out,'-af','astats=metadata=0:measure_perchannel=none:measure_overall=Peak_level+Number_of_samples','-f','null','-'])
  if r.returncode:raise ValueError(r.stderr)
  peak=float(re.search('Peak level dB: (.*)',r.stderr)[1])
  count=int(float(re.search('Number of samples: (.*)',r.stderr)[1]))
  if abs(count-sum(samples))>1024:raise ValueError((count,sum(samples)))
  if peak<-.1:break
 else:raise ValueError('Peak '+str(peak))
 out.replace(final);out=final
 data=dict(file=out.name,samples=samples,warnings=warnings,peak=peak,extra=-attempt*1.5,digest=hashlib.sha256(out.read_bytes()).hexdigest())
 info.write_text(json.dumps(data))
 print(tape['name'],peak,flush=True)
 return dict(tape,**data)
# Exclude withdrawn recordings even if the source files are renamed.
WITHDRAWN_PCM = {
 'SHA256=1b5eb754047baf5a53f02dd6a4bb6c628360e51fb31d4de5cf13b68f7ccf5196',
 'SHA256=1bbf648198aa7eff44bbb699996ddb60b4e7ca513b011fa41592d1d8d59f9adb',
 'SHA256=f234c0b9dfd0e41e7b9aa31a866318a7449df0f4adc219da98e220b2367e247d',
 'SHA256=a0d90b1e5c364c49df14640f7130f8969be0812f0f80762e5d15998f2cf7c60c',
 'SHA256=7618b7dd65e8b720e351784c72cab4c695a872251b6cc74659aa0b30df8b49f9',
 'SHA256=360c1caf7479e491e8e75a962ce584971341c3b3407f79728a0cd6e419bcc5a7',
}
def allowed_track(row):
 import unicodedata
 tags=row.get('format',{}).get('tags',{})
 text=' '.join([row['path'],*(str(v) for k,v in tags.items() if k.lower() in ('artist','title','album_artist'))])
 folded=unicodedata.normalize('NFKD',text.casefold()).encode('ascii','ignore').decode()
 key=re.sub('[^a-z0-9]','',folded)
 return row['pcm'] not in WITHDRAWN_PCM and not re.search(r'geschwisterliebe|zillertaler(tue?rkenjae?ger|trkenjger)',key)

def convert(limit):
 tapes=catalog([r for r in scan() if allowed_track(r)],limit)
 with cf.ThreadPoolExecutor(6) as pool:result=list(pool.map(encode,tapes))
 (cache/('manifest-'+hashlib.sha256(str(root).encode()).hexdigest()[:12]+'.json')).write_text(json.dumps(result,ensure_ascii=False),encoding='utf8')
 return result
if __name__=='__main__' and len(sys.argv)==5:convert(int(sys.argv[4]))
