from pathlib import Path
import json, math
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parent
W,H=880,690
ORIGIN=(315,643)
K=90/621 # target reference units / preview units, fixed for all poses
R=Image.Resampling.LANCZOS
S={p.stem:Image.open(p).convert('RGBA') for p in (ROOT/'sprites').glob('*.png') if not p.stem.endswith(('_faixa','_frente'))}
F={p.stem:Image.open(p).convert('RGBA') for p in (ROOT/'faces').glob('EF*.png') if not p.stem.endswith('_alinhado')}
# normalized anchors in cropped texture coordinates (x right, y down)
A={
'CA01-01':{'pivot':(.54,.92),'antenna':(.53,.065)},
'CA01-02':{'pivot':(.55,.87),'shoulder_near':(.15,.385),'shoulder_far':(.875,.295),'neck':(.51,.16)},
'CA01-03':{'pivot':(.51,.33),'hip_near':(.145,.47),'hip_far':(.85,.48)},
'CA01-06':{'pivot':(.35,.14),'sole':(.53,.99)},
'CA02-01':{'pivot':(.12,.58)},'CA02-02':{'pivot':(.16,.66),'grip':(.58,.51)},
'CA02-03':{'pivot':(.36,.50),'grip_rear':(.23,.50),'grip_front':(.48,.50),'impact_lower':(.82,.975),'impact_upper':(.82,.03)},
'CA02-04':{'pivot':(.18,.96)},'CA02-05':{'pivot':(.5,.89),'top':(.5,.1)},'CA02-06':{'pivot':(.70,.27),'knot':(.46,.31)},}
# local texture matrix: uniform scale, rotation in screen coordinates (positive clockwise)
def matrix(im,anchor,at,width,angle=0,flip=False):
 s=width/im.width; t=math.radians(angle); c=math.cos(t); sn=math.sin(t); L=np.array([[c,-sn],[sn,c]])@np.diag([-s if flip else s,s]); p=np.array(anchor)*im.size; return np.column_stack((L,np.array(at)-L@p))
def pt(m,im,uv): return tuple(m[:,:2]@(np.array(uv)*im.size)+m[:,2])
def game(p): return [round((p[0]-ORIGIN[0])*K,4),round((p[1]-ORIGIN[1])*K,4)]
def warp(im,m,shape=(W,H)):
 a=np.asarray(im).astype('float32')/255; a[:,:,:3]*=a[:,:,3:4]; b=cv2.warpAffine(a,m,shape,flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); b[:,:,:3]/=np.maximum(b[:,:,3:4],1e-6);return Image.fromarray(np.uint8(np.clip(b*255+.5,0,255)))
def front_boot(im):
 # retain front rim and lower boot; hand-drawn boundary follows the lower lip of the socket
 mask=Image.new('L',im.size);d=ImageDraw.Draw(mask); p=[(0,.21),(.12,.16),(.23,.19),(.36,.205),(.48,.19),(.60,.15),(.67,.12),(1,.12),(1,1),(0,1)];d.polygon([(round(x*im.width),round(y*im.height)) for x,y in p],fill=255);arr=np.array(im);arr[:,:,3]=np.minimum(arr[:,:,3],np.array(mask));return Image.fromarray(arr)
front_boot(S['CA01-06']).save(ROOT/'sprites'/'CA01-06_frente.png')
# Make separate uniform-width, cap-free source strips, without changing original sprites.
STR={}
for key in ['CA01-04','CA01-05']:
 im=S[key]; a=np.array(im); sub=a[round(im.height*.20):round(im.height*.80)]; alpha=sub[:,:,3]; cols=np.where((alpha>=128).sum(axis=0)>len(sub)*.75)[0]; lo=max(0,int(cols.min())-4);hi=min(im.width,int(cols.max())+5); strip=Image.fromarray(sub[:,lo:hi]); strip.save(ROOT/'sprites'/f'{key}_faixa.png'); STR[key]=np.array(strip)
# Facial overlays share EXACT head-local texture dimensions, use controlled individual placements.
head=S['CA01-01']; face_meta={}; overlays={}
for key,im in F.items():
 # screen coordinates in head texture; place each as group, keeping relative positions intact.
 width_frac={'EF01-01':.34,'EF01-02':.34,'EF01-03':.35,'EF01-04':.34,'EF01-05':.35,'EF01-06':.34}[key]
 ww=round(head.width*width_frac);hh=round(ww*im.height/im.width);cx=.656*head.width;cy={'EF01-01':.53,'EF01-02':.568,'EF01-03':.54,'EF01-04':.535,'EF01-05':.545,'EF01-06':.55}[key]*head.height
 x=round(cx-ww/2);y=round(cy-hh/2);overlay=Image.new('RGBA',head.size);overlay.alpha_composite(im.resize((ww,hh),R),(x,y));overlays[key]=overlay;overlay.save(ROOT/'faces'/f'{key}_alinhado.png')
 # Verify that opaque facial pixels fall within the green visor (reflections are black and allowed).
 rgb=np.asarray(head)[:,:,:3].astype(int); green=(rgb[:,:,1]>rgb[:,:,0]+30)&(rgb[:,:,2]>rgb[:,:,0]+20)&(rgb[:,:,1]>90); green=cv2.morphologyEx(green.astype('uint8'),cv2.MORPH_CLOSE,np.ones((41,41),np.uint8))>0; opaque=np.asarray(overlay)[:,:,3]>=128; face_meta[key]={'rect_head_px':[x,y,ww,hh],'canvas_head_px':list(head.size),'fraction_opaque_on_green':round(float((green&opaque).sum()/max(1,opaque.sum())),5)}
# Render using explicit pivots, and record exact transforms for reconstruction.
def render(name,guard=False,face='EF01-01'):
 canvas=Image.new('RGBA',(W,H)); records={}; layers=[]
 def add(tag,key,at,width,angle=0,flip=False,anchor='pivot',override=None,record=True):
  im=S[key]; m=matrix(im,A[key][anchor],at,width,angle,flip);canvas.alpha_composite(warp(override or im,m));layers.append(tag)
  if record: records[tag]={'sprite':key,'pivot_uv':list(A[key][anchor]),'pivot_game':game(at),'width_game':round(width*K,4),'angle_clockwise_deg':angle,'flip_x':flip,'matrix_preview':m.tolist(),'anchors_game':{k:game(pt(m,im,v)) for k,v in A[key].items()}}
  return m
 def limb(tag,key,p0,p1,p2,width):
  src=STR[key]; sh,sw=src.shape[:2]; t=np.linspace(0,1,96)[:,None];p=(1-t)**2*np.array(p0)+2*(1-t)*t*np.array(p1)+t**2*np.array(p2); ds=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; ds/=ds[-1];
  x0=max(0,int(p[:,0].min()-width));x1=min(W,int(p[:,0].max()+width+2));y0=max(0,int(p[:,1].min()-width));y1=min(H,int(p[:,1].max()+width+2));Y,X=np.mgrid[y0:y1,x0:x1].astype('float32'); D=np.full(X.shape,1e9,np.float32);U=np.zeros_like(X);V=np.zeros_like(X)
  for i,(a,b) in enumerate(zip(p[:-1],p[1:])):
   d=b-a;ln=np.linalg.norm(d);q=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1])/ln**2,0,1);dx=X-a[0]-q*d[0];dy=Y-a[1]-q*d[1];dd=dx*dx+dy*dy;hit=dd<D;D[hit]=dd[hit];U[hit]=((dx*(-d[1])+dy*d[0])/ln/width+.5)[hit];V[hit]=(ds[i]+q*(ds[i+1]-ds[i]))[hit]
  arr=cv2.remap(src,U*(sw-1),V*(sh-1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);arr[:,:,3][D>(width/2)**2]=0;canvas.alpha_composite(Image.fromarray(arr),(x0,y0));layers.append(tag);records[tag]={'sprite':key+'_faixa','bezier_game':[game(p0),game(p1),game(p2)],'width_game':round(width*K,4),'uv_direction':'top to bottom'}
 # neutral and guard share rigid sizes; only poses change.
 footN=(232,544) if not guard else (218,544);footF=(403,544) if not guard else (422,544)
 torso=(315,461) if not guard else (327,462); pelvis=(315,470) if not guard else (323,473)
 mT=matrix(S['CA01-02'],A['CA01-02']['pivot'],torso,166,0 if not guard else 7);mP=matrix(S['CA01-03'],A['CA01-03']['pivot'],pelvis,108,0 if not guard else -3)
 shN=pt(mT,S['CA01-02'],A['CA01-02']['shoulder_near']);shF=pt(mT,S['CA01-02'],A['CA01-02']['shoulder_far']);hipN=pt(mP,S['CA01-03'],A['CA01-03']['hip_near']);hipF=pt(mP,S['CA01-03'],A['CA01-03']['hip_far']);neck=pt(mT,S['CA01-02'],A['CA01-02']['neck']);
 # align sole using same size, derive ground reference below.
 for tag,at in [('bota_distante',footF),('bota_proxima',footN)]:add(tag,'CA01-06',at,139)
 limb('perna_distante','CA01-05',hipF,(footF[0]+4,hipF[1]+22),footF,26)
 limb('perna_proxima','CA01-05',hipN,(footN[0]-1,hipN[1]+29),footN,26)
 for tag,at in [('bota_distante_frente',footF),('bota_proxima_frente',footN)]:add(tag,'CA01-06',at,139,override=front_boot(S['CA01-06']),record=False)
 # hammer and hands: two fixed tool-local grips. Use hand-local grip pivot, derive wrist from same transform.
 if guard:
  tool_at=(443,442); tool_ang=-35; tool_w=370; tm=matrix(S['CA02-03'],A['CA02-03']['pivot'],tool_at,tool_w,tool_ang)
  grN=pt(tm,S['CA02-03'],A['CA02-03']['grip_rear']);grF=pt(tm,S['CA02-03'],A['CA02-03']['grip_front']);hw=88;ha=tool_ang+35
  hN=matrix(S['CA02-02'],A['CA02-02']['grip'],grN,hw,ha);hF=matrix(S['CA02-02'],A['CA02-02']['grip'],grF,hw,ha-8)
  wrN=pt(hN,S['CA02-02'],A['CA02-02']['pivot']);wrF=pt(hF,S['CA02-02'],A['CA02-02']['pivot']);
 else:wrN=(176,443);wrF=(468,414)
 limb('braco_distante','CA01-04',shF,(shF[0]+30,shF[1]+52),wrF,23)
 add('pelve','CA01-03',pelvis,108,0 if not guard else -3);add('tronco','CA01-02',torso,166,0 if not guard else 7)
 limb('braco_proximo','CA01-04',shN,(shN[0]-30,shN[1]+48),wrN,23)
 # scarf collar is above torso, neck overlaps its inner opening.
 scarf=(neck[0]+1,neck[1]-2);add('lenco','CA02-06',scarf,183,0 if not guard else 7)
 add('pescoco','CA02-05',(neck[0],neck[1]+14),37,0 if not guard else 7)
 hp=(neck[0]+5,neck[1]-32);hm=matrix(head,A['CA01-01']['pivot'],hp,350,0 if not guard else 4);ant=pt(hm,head,A['CA01-01']['antenna']);add('antena','CA02-04',ant,60,0 if not guard else -7)
 add('cabeca','CA01-01',hp,350,0 if not guard else 4);canvas.alpha_composite(warp(overlays[face],hm));layers.append('expressao');records['expressao']={'sprite':face+'_alinhado','same_transform_as':'cabeca'}
 if guard:
  add('marreta','CA02-03',tool_at,tool_w,tool_ang)
  add('mao_distante','CA02-02',grF,hw,ha-8,anchor='grip');add('mao_proxima','CA02-02',grN,hw,ha,anchor='grip')
 else:
  add('mao_distante','CA02-01',wrF,115,-5);add('mao_proxima','CA02-01',wrN,108,150,False)
 canvas.save(ROOT/'previews'/f'{name}.png');return canvas,{'layers_back_to_front':layers,'layer_aliases':{'bota_distante_frente':{'transform_of':'bota_distante','sprite':'CA01-06_frente'},'bota_proxima_frente':{'transform_of':'bota_proxima','sprite':'CA01-06_frente'}},'parts':records,'bbox_preview':canvas.getchannel('A').getbbox()}
if __name__=='__main__':
 neutral,n=render('neutro');guard,g=render('guarda',True);meta={'status':'calibracao candidata; validacao Godot pendente','coordinates':'Godot: x direita, y baixo; origem nos pes; valores em unidades de jogo','preview_canvas':[W,H],'origin_preview':ORIGIN,'scale_preview_to_game':K,'hitbox':[48,72],'native_anchor_uv':A,'face_alignment':face_meta,'poses':{'neutro':n,'guarda':g}}
 (ROOT/'rig_ma02.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False))
 for zoom in [1,.7272727]:
  for name,im in [('neutro',neutral),('guarda',guard)]:
   size=(round(W*K*zoom),round(H*K*zoom));im.resize(size,R).save(ROOT/'previews'/f'{name}_zoom_{zoom:.3f}.png')
 for key,overlay in overlays.items():
  im=head.copy();im.alpha_composite(overlay);im.thumbnail((420,300));im.save(ROOT/'previews'/f'{key}_teste.png')
 print('bbox',n['bbox_preview'],g['bbox_preview'],'face',face_meta)
