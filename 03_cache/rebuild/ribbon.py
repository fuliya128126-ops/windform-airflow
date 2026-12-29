"""Read Ribbon in SilkLab.blend, preserving the original timeline position."""
import bpy
import numpy as np
s=bpy.context.scene;ob=s.objects.get('Ribbon')
assert ob and ob.modifiers[0].type=='CLOTH' and ob.modifiers[0].point_cache.is_baked
assert len(ob.data.vertices)==469 and s.frame_start==1 and s.frame_end==240
p=np.zeros((240,67,7,3),np.float32)
frame=s.frame_current
try:
    for k in range(1,241):
        s.frame_set(k)
        ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        ev.data.vertices.foreach_get('co',p[k-1].reshape(-1))
finally:
    s.frame_set(frame)
p=p.astype(float)
from math import pi,cos,sin
frames,N,C,_=p.shape
def sm(x,a,b):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3-2*t)
def blur(v,r,axis=0):
    c=np.arange(-r,r+1);w=np.exp(-2.1*c**2/r**2);w/=sum(w)
    return sum(np.take(v,(np.arange(v.shape[axis])+i).clip(0,v.shape[axis]-1),axis=axis)*j for i,j in zip(c,w))
center=blur(blur(p.mean(2),3),2,1)
diff=np.diff(center,axis=1)
norm=lambda x:x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-7)
diff=norm(diff)
f=np.arange(1,241)[:,None];u=np.linspace(0,1,N)[None,:];v=u[:,1:]
phase=v*9.8-(f-86)*.256
lift=sm(f-12*v,79,97)*(1-sm(f-8*v,184,216))
osc=sm(f-10*v,179,204)*(1-sm(f-6*v,204,235))
# Keep physical delay and bend while smoothing sub-grid flutter and directing a travelling fold.
ang=-pi/2+lift*(1.59+.54*np.cos(phase)+.14*np.sin(phase*.52))+.10*np.sin(7*v)*(.5+v)*(1-lift)+.24*np.sin((f-v*12-200)*.216)*osc
base=np.stack([np.cos(ang),.15*np.sin(5*v)*np.ones_like(f)+.17*lift*np.sin(phase-.7),np.sin(ang)],axis=2)
vec=norm(.54*diff+.46*base)
centers=np.concatenate([center[:,0:1,:],center[:,0:1,:]+np.cumsum(vec*(2.105/(N-1)),axis=1)],1)
T=norm(np.gradient(centers,axis=1));B=norm(np.cross(T,np.array([0,1,0])));U=norm(np.cross(B,T))
act=sm(f-u*10,80,105)*(1-sm(f-12*u,191,218))
tw=.48+(.86*np.sin(u*6)-.53*u)*(1-act)+act*(1.06*np.sin(9*u-.211*(f-85)+.2)+.1)+.18*np.sin(u*9.5+f*.13)*sm(f-u*10,185,205)*(1-sm(f-u*6,209,239))
wd=norm(B*np.cos(tw[:,:,None])+U*np.sin(tw[:,:,None]))
wt=sm(u,0,.110)[...,None];wd=norm(wt*wd+(1-wt)*np.array([cos(.48),sin(.48),0]))
normal=norm(np.cross(T,wd))
out=np.zeros_like(p)
for j in range(C):
    q=j/(C-1)-.5
    layer=centers+(.241*q)*wd+normal*((q*q-.08)*.056*sm(u,0,.2)*(np.sin(7*u-.14*f)*act+.43))[:,:,None]
    layer+=T*(.059*sm(u,.87,1)*q*2)[:,:,None]
    out[:,:,j,:]=layer
out[:,0,:,:]=p[0,0,:,:]
out[:76]=out[75]
assert np.isfinite(out).all()
result=out.astype('<f4')
