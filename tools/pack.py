from music import *
import struct,shutil,csv,io,xml.etree.ElementTree as ET
from PIL import Image,ImageDraw,ImageFont
limit,binpath,mod,prefix,pbo,title=sys.argv[4:10]
binpath,mod=Path(binpath),Path(mod)
stage=cache/prefix
srv=mod/'ServerFiles'
for p in (stage,srv,mod/'Keys',mod/'Addons'):p.mkdir(exist_ok=True,parents=True)
def write(path,s):path.write_text(s,encoding='utf8')
def checked(args):
 r=run(args)
 if r.returncode:raise RuntimeError((args,r.stdout,r.stderr))
 return r.stdout
def clock(n):
 m,s=divmod(int(n/44100),60)
 return f'{m:02}:{s:02}'
def short(t):
 band=t['band']
 vol=re.search(r' Vol\. (\d+)$',t['name'])
 album={'20 Jahre – Live in Frankfurt':'Frankfurt','Buch der Erinnerung':'Buch der Erinnerung','Sammlung':'','Mix':'','Die fetten Jahre':'Fette Jahre','Im Auftrag des Herrn':'Im Auftrag','Never Mind The Hosen':'Never Mind','Das ist nicht die ganze Wahrheit':'Die ganze Wahrheit','Debil (Jungsseite+Mädchenseite)':'Debil','Die Bestie in Menschengestalt':'Die Bestie','Im Schatten der Ärzte':'Im Schatten','Nach uns die Sintflut':'Sintflut','Rock_N_Roll Realschule':'Realschule','Runter mit den Spendierhosen, Unsichtbarer':'Spendierhosen','Wir Wollen Nur Deine Seele':'Deine Seele','der Ausverkauf geht weiter':'Ausverkauf','Der Kanzler singt':'Kanzler','Die Ärzte':'Die Ärzte'}.get(t['album'],t['album'])
 if album==band:album=''
 return ' '.join(x for x in (band,album,vol[1] if vol else '') if x)
def label(t,n,dest):
 # Original colour map using the cassette shell's UV coordinates.
 accent=['#ef653e','#418a96','#da9a27','#8472a7','#bd485f','#638753'][n%6]
 im=Image.new('RGB',(1024,512),'#222426');d=ImageDraw.Draw(im)
 ink='#191d20';paper='#efe3c5'
 d.rounded_rectangle((6,1,606,395),18,'#282928','#464743',3)
 d.rounded_rectangle((43,39,567,283),9,paper)
 d.rectangle((43,104,567,248),accent)
 d.rounded_rectangle((128,119,480,237),8,ink,paper,4)
 d.rectangle((238,135,370,224),'#37332f')
 for x in (180,430):
  d.ellipse((x-41,140,x+41,222),'#716953',paper,3)
  d.ellipse((x-29,152,x+29,210),ink)
 for x in (27,584):
  for y in (22,377):
   d.ellipse((x-10,y-10,x+10,y+10),'#777568',ink,2);d.line((x-5,y+4,x+5,y-4),ink,3)
 def fit(s,x,y,w,h,color=ink):
  font=ImageFont.truetype('arialbd.ttf',h)
  box=font.getbbox(s)
  line=Image.new('L',(box[2]-box[0]+2,box[3]-box[1]+2))
  ImageDraw.Draw(line).text((1-box[0],1-box[1]),s,255,font=font)
  line=line.resize((min(w,line.width),line.height),Image.Resampling.LANCZOS)
  im.paste(color,(x,y,x+line.width,y+line.height),line)
 fit(t['band'].upper(),56,46,492,26)
 fit(t['name'].split(' — ')[-1],56,76,492,22)
 fit('A',61,139,55,64,paper);fit(f'{n:02}',490,155,65,47,paper)
 fit(prefix.strip('_').replace('_','  ')+'     /     STEREO     •     '+clock(sum(t['samples']))+'     /     TYPE I',57,254,488,21)
 for x in range(50,560,9):d.line((x,240,x,246),paper,2)
 # Draw the guide plate, countersinks and recessed tape window
 d.rounded_rectangle((96,294,514,398),7,fill='#373a3d',outline='#494c4f',width=2)
 for x in [161,233,377,449]:
  r=17 if x in (161,449) else 12
  d.ellipse((x-r,360-r,x+r,360+r),'#111315','#636360',2)
 for x in [24,546]:
  d.rounded_rectangle((x,302,x+39,346),3,'#1f2123','#404040',2)
 d.rounded_rectangle((230,128,378,229),5,'#0e1113','#53524e',2)
 d.rectangle((238,136,370,221),'#413935')
 for x in (202,408):
  for y in range(137,222):
   w=int((76**2-(y-180)**2)**.5)
   x1,x2=max(238,x-w),min(370,x+w)
   if x1<x2:d.line((x1,y,x2,y),'#242323')
 for x in range(252,366,13):d.line((x,211,x,216),'#aaa088',2)
 for y,c in [(184,'#292b2e'),(235,'#9d9a8d'),(307,'#535353'),(410,'#101113')]:d.rectangle((780,y-16,925,y+16),c)
 both=Image.new('RGB',(1024,1024));both.paste(im,(0,0))
 d.rectangle((49,125,122,232),fill=accent)
 fit('B',61,139,55,64,paper)
 both.paste(im,(0,512));im=both
 png=dest.with_suffix('.png');im.save(png)
 dest.unlink(missing_ok=True)
 checked([binpath/'ImageToPAA/ImageToPAA.exe',png,dest])
 assert dest.stat().st_size>1000
def pack(files,dst):
 # DayZ uncompressed PBO with an extended header and SHA-1 trailer
 with dst.open('wb') as f:
  f.write(b'\0sreV'+bytes(16)+b'product\0dayz ugc\0prefix\0'+prefix.encode()+b'Pack\0\0')
  for name,p in files.items():f.write(name.encode()+bytes(17)+struct.pack('<I',p.stat().st_size))
  f.write(bytes(21))
  for p in files.values():
   with p.open('rb') as src:shutil.copyfileobj(src,f,1048576)
 h=hashlib.sha1()
 with dst.open('rb') as f:
  while chunk:=f.read(1048576):h.update(chunk)
 with dst.open('ab') as f:f.write(b'\0'+h.digest())
 # Parse back every header and compare every payload.
 with dst.open('rb') as f:
  def z():
   b=b''
   while (c:=f.read(1)) and c!=b'\0':b+=c
   return b.decode()
  assert f.read(21)==b'\0sreV'+bytes(16)
  props={}
  while key:=z():props[key]=z()
  assert props['prefix']==prefix+'Pack'
  for name,p in files.items():assert z()==name and struct.unpack('<5I',f.read(20))[-1]==p.stat().st_size
  assert f.read(21)==bytes(21)
  for p in files.values():assert f.read(p.stat().st_size)==p.read_bytes()
  assert f.read()==b'\0'+h.digest()
def build(tapes):
 assert tapes
 vehicles=[];shaders=[];sets=[];classes=[];files={};tracks=[];issues=[];allrows=[]
 xml=ET.Element('types');base=prefix+'Pack'
 for n,t in enumerate(tapes,1):
  ident=prefix+'Zen_Cassette_'+hashlib.sha256(t['name'].encode()).hexdigest()[:10].upper()
  if prefix=='DDM_GMP_' and t['band']=='Fun Cassette' and t['name']!='Fun Cassette Vol. 1':
   raise ValueError('Reserved cassette slot. Use a different group name for additional compilations.')
  classes.append(ident)
  sound='audio\\'+ident;tex='labels\\'+ident+'_co.paa'
  path=stage/(ident+'_co.paa')
  label(t,n,path)
  mesh='models\\'+ident+'.p3d'
  model=stage/(ident+'.p3d')
  template=Path(__file__).with_name('DDM_Cassette.template').read_bytes()
  assert template.count(b'DDM_TEMPLATE_CO.paa')==1206
  model.write_bytes(template.replace(b'DDM_TEMPLATE_CO.paa',(base+'\\'+tex).encode('ascii')))
  files[mesh]=model
  files[tex]=path;files[sound+'.ogg']=cache/t['file']
  total=sum(t['samples']);secs=math.ceil(total/44100)
  name=t['name'];tracks.append(f"\n{n:02}   {name}   [{clock(total)}]\n{ident}")
  start=0
  for j,(s,length) in enumerate(zip(t['songs'],t['samples']),1):
   tracks.append(f"{j:02}   {clock(start)}   {s['artist']} — {s['title']}   ({clock(length)})")
   notes=[]
   if s['repair']:notes.append('ID3 before RIFF, recovered')
   if s['path'] in t['warnings']:notes.append('decoder errors')
   if abs(length/44100-s['seconds'])>2:notes.append('duration mismatch >2s')
   if notes:issues.append(s['path']+' | '+', '.join(notes))
   allrows.append([ident,name,j,clock(start),round(length/44100,4),s['artist'],s['album'],s['title'],s['path'],s['size'],s['streams'][0]['codec_name'],s['streams'][0]['sample_rate'],s['lufs'],round(s['gain']+t['extra'],2),s['hash'],s['pcm'],', '.join(notes),json.dumps(s['format'].get('tags',{}),ensure_ascii=False)])
   start+=length
  def clean_title(value):
   return re.sub(r'\s*(?:[_‐‑‒–—―−|/-]+)\s*',' ',value).strip()
  album_name,_,part=name.partition(' — ')
  fields=[clean_title(album_name)]
  if part and part!=album_name:fields.append(clean_title(part))
  fields.extend([f"{len(t['songs'])} Titel",clock(total)])
  for song in t['songs']:
   track=clean_title(song['title'])
   if song['artist'] not in (t['band'],'Unbekannt'):
    track=clean_title(song['artist'])+' '+track
   fields.append(track)
  desc=' / '.join(fields)
  def q(x):return ' '.join(x.split()).replace('"',"'").replace('\\','/')
  vehicles.append(f'''class {ident}: Zen_Cassette_Base {{
 scope=2; displayName="{q(short(t))}"; descriptionShort="{q(desc)}";
 isMusic=1; copyrighted=1; playSeconds={secs};
 model="\\{base}\\{mesh}";
}};''')
  shaders.append(f'class {ident}_SoundShader: Zen_Cassette_SoundShader_Base {{ samples[]={{{{"{base}\\{sound}",1}}}}; }};')
  sets.append(f'class {ident}_SoundSet {{ soundShaders[]={{"{ident}_SoundShader"}}; }};')
  xml.append(ET.fromstring(f'''<type name="{ident}"><nominal>1</nominal><lifetime>21600</lifetime><restock>7200</restock><min>1</min><quantmin>-1</quantmin><quantmax>-1</quantmax><cost>100</cost><flags count_in_cargo="0" count_in_hoarder="0" count_in_map="1" count_in_player="0" crafted="0" deloot="0"/><category name="tools"/><tag name="shelves"/><usage name="Town"/><usage name="Village"/><usage name="School"/></type>'''))
 assert len(set(classes))==len(tapes) and len({short(t) for t in tapes})==len(tapes)
 ET.indent(xml);ET.ElementTree(xml).write(srv/'types.xml',encoding='utf-8',xml_declaration=True)
 assert [e.attrib['name'] for e in ET.parse(srv/'types.xml').getroot()]==classes
 write(srv/'Classnames.txt','\n'.join(classes)+'\n')
 write(srv/'TraderConfig.txt','<Category> '+title+'\n'+''.join(c+', *, 5000, 2500\n' for c in classes))
 write(srv/'Tracklist.txt',title+'   /   1.0.1\n'+'\n'.join(tracks)+'\n')
 with (mod.parent/(prefix+'Catalog.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow('class cassette track start seconds artist album title source bytes codec Hz LUFS gain_dB SHA256 PCM_SHA256 warnings tags'.split());w.writerows(allrows)
 config='\n'.join([f'class CfgPatches {{ class {base} {{ requiredVersion=0.1; requiredAddons[]={{"DZ_Data","ZenMusicBase"}}; }}; }};',
 'class CfgVehicles { class Zen_Cassette_Base;',*vehicles,'};','class CfgSoundShaders { class Zen_Cassette_SoundShader_Base;',*shaders,'};','class CfgSoundSets {',*sets,'};'])
 cpp=stage/'config.cpp';write(cpp,config);files['config.cpp']=cpp
 checked([binpath/'CfgConvert/CfgConvert.exe','-bin','-dst',stage/'config.bin',cpp])
 assert (stage/'config.bin').read_bytes().startswith(b'\x00raP')
 for name in files:
  if name.endswith('.ogg'):assert config.count(base+'\\'+name[:-4]+'"')==1
  if name.endswith('.p3d'):assert config.count(base+'\\'+name+'"')==1
 for c in classes:
  for suffix in ('','_SoundShader','_SoundSet'):assert config.count('class '+c+suffix+' ')+config.count('class '+c+suffix+':')==1
 dst=mod/'Addons'/(pbo+'.pbo')
 pack(files,dst)
 write(mod/'mod.cpp',f'name="{title}";\nauthor="DDM";\nversion="1.0.1";\noverview="Zen Music | {len(classes)} Kassetten";\n')
 if (prefix,pbo,mod.name)==('DDM_GMP_','ddm_german_music','@DDM_GermanMusicPack'):
  write(mod/'meta.cpp','protocol = 1;\npublishedid = 3861569804;\nname = "DDM German Music Pack";\n')
 write(mod/'CHANGELOG.md',f'# 1.0.1\n\n{len(classes)} Kassetten · {len(allrows)} Titel · Zen Music · Central Economy · Dr_J0nes Trader\n')
 candidates=defaultdict(list)
 for r in allrows:
  candidates[r[5].casefold(),re.sub(r'[^\w]','',r[7].casefold())].append((r[8],r[4]))
 possible=[v for v in candidates.values() if len(v)>1]
 write(mod.parent/(prefix+'SimilarTitles.json'),json.dumps(possible,ensure_ascii=False,indent=2))
 report=dict(similar_title_groups=len(possible),named_albums=len(set((t['band'],t['album']) for t in tapes if t['album'] not in ('Singles','Sammlung','Mix'))),tracks=len(allrows),artists=sorted(set(r[5] for r in allrows)-{'Unbekannt'}),unknown=sum(r[5]=='Unbekannt' for r in allrows),groups=len(set((t['band'],t['album']) for t in tapes)),tapes=len(classes),bytes=sum(r[9] for r in allrows),seconds=sum(r[4] for r in allrows),pcm_duplicates=len(allrows)-len(set(r[15] for r in allrows)),peak_dbfs=max(t['peak'] for t in tapes),issues=issues,entries=len(files),pbo_bytes=dst.stat().st_size,config_xml_payload='PASS',game='Not tested by builder')
 write(mod.parent/(prefix+'Report.json'),json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':build(convert(int(limit)))
