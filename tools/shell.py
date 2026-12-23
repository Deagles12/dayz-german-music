"""Optional source for the reusable DDM cassette mesh. Requires py3d-dayz 1.10.1."""
from pathlib import Path
import py3d as p, math as m
assert p.IS_DAYZ_FORK
model=p.P3D()
def new(res):
 global lod,ids
 lod=p.LOD();lod.resolution=res;ids={};model.lods.append(lod)
def point(v):
 key=tuple(round(t,6) for t in v)
 if key not in ids:
  a=p.Point();a.coords=tuple(t/1000 for t in v);ids[key]=len(lod.points);lod.points.append(a)
 return ids[key]
def face(v,side=0,flat=None):
 a,b,c=v[:3];u=[j-i for i,j in zip(a,b)];w=[j-i for i,j in zip(a,c)]
 cross=[u[i-2]*w[i-1]-u[i-1]*w[i-2] for i in range(3)]
 length=m.hypot(*cross);assert length>1e-7
 f=p.Face(lod.points,lod.facenormals)
 f.texture='DDM_TEMPLATE_CO.paa' if lod.resolution<100 else ''
 for xyz in v:
  x,y,z=xyz;pt=p.Vertex(lod.points,lod.facenormals);pt.point_index=point(xyz);pt.normal_index=len(lod.facenormals)
  pt.uv=flat or ((305+6*x*side)/1024,(198-6*y+(512 if side==-1 else 0))/1024)
  f.vertices.append(pt)
 lod.faces.append(f);lod.facenormals.append(tuple(i/length for i in cross))
dark=(.8,.18);light=(.82,.23);edge=(.83,.3);black=(.85,.4)
def rect(x,y,w,h):return [(x-w,y-h),(x+w,y-h),(x+w,y+h),(x-w,y+h)]
def bevel(w,h,c):
 return [(-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),(w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c)]
def panel(poly,z,s,flat=None):
 face([(x*s,y,-s*z) for x,y in poly],s,flat)
def strip(a,b,s,za,zb,color=None,inside=False):
 for j in range(len(a)):
  i=j-1
  pts=[a[i],a[j],b[j],b[i]]
  verts=[(x*s,y,-s*z) for (x,y),z in zip(pts,[za,za,zb,zb])]
  face(verts[::-1] if inside else verts,s,color)
def cap(poly,z,s,color):
 x=sum(i[0] for i in poly)/len(poly);y=sum(i[1] for i in poly)/len(poly)
 for j in range(len(poly)):panel([(x,y),poly[j-1],poly[j]],z,s,color)
def circle(x,y,r,n):return [(x+r*m.cos(2*m.pi*k/n),y+r*m.sin(2*m.pi*k/n)) for k in range(n)]
def screw(x,y,s,z):
 outer=circle(x,y,1.52,12);inner=circle(x,y,1.18,12)
 strip(outer,inner,s,z,z+.22,edge);cap(inner,z+.22,s,light)
 panel(rect(x,y,.82,.15),z+.24,s,black);panel(rect(x,y,.15,.82),z+.245,s,black)
new(0)
for s in [1,-1]:
 # In local face coordinates +X always reads left to right.
 frame=bevel(49.35,31.65,1.65);outside=bevel(50,32.3,2.2)
 strip(outside,frame,s,4.45,5.1,edge)
 strip(outside,outside,s,0,4.45,dark)
 strip(bevel(50.05,32.35,2.2),bevel(50.05,32.35,2.2),s,0,.21,black)
 # Plate around two through-bores
 panel([(-49.35,12),(49.35,12),(49.35,30),(-49.35,30)],5.1,s)
 panel([(-49.35,-30),(49.35,-30),(49.35,-6.4),(-49.35,-6.4)],5.1,s)
 panel([(-49.35,30),(49.35,30),(47.7,31.65),(-47.7,31.65)],5.1,s)
 panel([(-47.7,-31.65),(47.7,-31.65),(49.35,-30),(-49.35,-30)],5.1,s)
 for x1,x2 in [(-49.35,-30.033333),(-11.633333,11.633333),(30.033333,49.35)]:
  panel([(x1,-6.4),(x2,-6.4),(x2,12),(x1,12)],5.1,s)
 for x in [-125/6,125/6]:
  y=2.8;outer=circle(x,y,1,48)
  square=[(x+(a-x)*9.2/max(abs(a-x),abs(b-y)),y+(b-y)*9.2/max(abs(a-x),abs(b-y))) for a,b in outer]
  rim=circle(x,y,5.9,48); bore=circle(x,y,5.25,48)
  strip(square,rim,s,5.1,5.1);strip(rim,bore,s,5.1,4.72,light)
  strip(bore,bore,s,4.72,0,dark)
  for j in range(6):
   k=j*8
   tooth=[(x+radius*m.cos(k2*m.pi/24),y+radius*m.sin(k2*m.pi/24)) for k2,radius in [(k-1,5.35),(k+1,5.35),(k+1,4.35),(k-1,4.35)]]
   panel(tooth,4.1,s,light);strip(tooth,tooth,s,0,4.1,light)
 for x in (-46.3,46.3):
  for y in (-29.35,29.35):screw(x,y,s,5.1)
 bottom=[(-35,-32.25),(35,-32.25),(31,-16),(-31,-16)]
 top=[(-34.25,-32.25),(34.25,-32.25),(30.25,-16.65),(-30.25,-16.65)]
 strip(bottom,top,s,5.1,6.25,edge);panel(top,6.25,s)
 screw(0,-19.8,s,6.25)
 for x in (-24,-12,12,24):
  cap(circle(x,-27,2.5 if abs(x)==24 else 1.6,16),6.28,s,black)
 for j in range(25):
  panel(rect(-21+j*1.75,-31,.32,.74),6.3,s,edge)
lod.properties['lodnoshadow']='1'
for kind in ('geometry','view_geometry','fire_geometry'):
 new(p.LOD_RESOLUTIONS[kind]);poly=rect(0,0,50,32)
 for s in (1,-1):panel(poly,5.5,s)
 strip(poly,poly,1,-5.5,5.5,dark)
 lod.set_selection('component01',range(6),range(8))
 if kind=='geometry':
  lod.set_total_mass(.025);lod.properties['autocenter']='0'
new(p.LOD_RESOLUTIONS['memory'])
for n,pos in [('invview',(0,0,-.225)),('boundingbox_min',(-.05,-.032,-.0063)),('boundingbox_max',(.05,.032,.0063)),('ce_center',(0,0,0)),('ce_radius',(.05,.032,.0063))]:lod.set_memory_point(n,pos)
path=Path(__file__).with_name('DDM_Cassette.template')
model.save(str(path),verify=True)
print([(len(l.points),len(l.faces)) for l in model.lods])
