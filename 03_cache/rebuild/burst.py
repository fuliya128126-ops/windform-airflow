"""Generate the frozen droplets and foil. motion() arrives from flight.py."""
import numpy as np
from numpy import pi,cos,sin
def poly_ball(lon,nring):
    pts=[(0,0,-1)];faces=[]
    for k in range(nring):
        e=np.pi*((k+1)/(nring+1)-.5)
        for j in range(lon):
            a=(j+.22*(k%2))*2*pi/lon
            pts.append((cos(a)*cos(e),sin(a)*cos(e),sin(e)))
    top=len(pts);pts.append((0,0,1))
    for k in range(nring):
        for j in range(lon):
            b=1+k*lon+j;c=1+k*lon+(j+1)%lon
            if k==0:faces.append((0,c,b))
            else:faces.append((b-lon,c-lon,c,b))
            if k==nring-1:faces.append((b,c,top))
    return np.asarray(pts),faces
def presets():
    chip=np.array([[-1,-.39,.05],[-.77,.39,0],[.55,.42,.045],[1,.12,.14],[.94,-.32,.14],[0,0,.13]])
    gf=[(5,i,(i+1)%5) for i in range(5)]
    micro=np.array([[-.8,0,-.71],[.8,0,-.71],[0,-.79,.5],[0,.79,.5]])
    return [(16,*poly_ball(18,11)),(156,*poly_ball(9,5)),(570,*poly_ball(5,2)),(410,chip,gf),(3180,micro,[(0,1,2),(0,3,1),(0,2,3),(1,3,2)])]
def norm(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),.000001)
def make_frames():
    rng=np.random.default_rng(121891)
    data=presets()
    N=sum(n for n,v,f in data);nv=sum(n*len(v) for n,v,f in data)
    idx=np.arange(N);kind=np.repeat(np.arange(5),[a[0] for a in data])
    def unit():return rng.random(N)
    def noise():return rng.standard_normal(N)
    u=unit();u[:16]=np.array([.22,.41,.29,.32,.44,.49,.52,.535,.56,.61,.62,.65,.76,.73,.82,.93])
    phase=2*pi*rng.integers(0,3,N)/3
    strand=unit()
    spin=u*8.83+phase+noise()*(.058+.163*strand**2)+.065*sin(18*u)
    span=(.282+.38*u+.247*sin(pi*u))
    spread=(.017+.127*unit())*noise()
    radii=span+spread
    radii[kind<2]*=.87
    radii[kind==0]*=.84
    scatter=unit()<.18
    radii[scatter]*=unit()[scatter]*1.55+.42
    radii=np.clip(radii,.175,1.16)
    x=.59+2.93*u+.040*noise()
    zc=-.415-.174*sin(pi*u)+.678*u**1.86
    spin[:16]=np.array([.24,1.66,2.87,-1.02,-1.34,2.82,.324,4.09,.824,1.921,3.18,5.95,1.62,2.6,4.87,.37])
    # Large glass beads on opposite banks of the lens path.
    fixed=np.array([[1.25,.153,-.36],[1.44,-.225,-.53],[1.78,-.155,-.328],[1.936,.16,-.56],[2.155,-.31,-.246],[2.33,.294,-.166],[2.53,-.242,-.635],[2.725,.159,.002],[2.8,-.416,-.293],[2.93,.444,-.47],[3.25,-.61,.46],[3.36,.11,-.412],[1.65,.59,-.762],[2.1,.517,-.04],[2.57,-.52,-.27],[3.29,-.32,.25]])
    r=np.select([kind==0,kind==1,kind==2,kind==3],[.038+.035*unit(),.013+.027*unit()**1.93,.004+.011*unit()**2,.017+.047*unit()**2],default=.0019+.0058*unit()**2.2)
    r[kind==1]*=.77;r[kind==2]*=.868;r[kind==3]*=.74;r[kind==4]*=.94
    r[:8]=[.047,.053,.075,.048,.067,.076,.041,.07]
    # Preserve a corridor through the particle sculpture for the physical camera.
    y0=radii*cos(spin);z0=zc+radii*sin(spin)
    ref=np.stack((x,y0,np.maximum(z0,-1.074+.017*sin(8*x))),axis=1)
    ref[:16]=fixed
    route=np.stack([motion(k)[:3] for k in np.arange(130,188,.25)])
    adjusted=ref.copy()
    for _ in range(4):
        dis=adjusted[:,None]-route[None,:]
        nn=(dis**2).sum(2).argmin(1)
        dv=dis[np.arange(N),nn]
        length=np.maximum(.00001,np.linalg.norm(dv,axis=1))
        padding=np.select((kind==0,kind==1,kind==2,kind==3),(.33,.27,.235,.23),default=.182)+r
        adjusted+=dv/length[:,None]*np.maximum(0,padding-length)[:,None]
    offset=adjusted-ref
    # Shapes of metal inclusions and water.
    dims=np.stack((1+.18*unit(),.91+.105*unit(),.89+.23*unit()),axis=1)
    dims[kind==3,0]*=1.27
    dims[kind==4,0]*=1.24
    start=96+u*14+unit()*12
    mult=.85+.27*unit()
    ang=unit()*2*pi;slip=noise();source=unit()*pi*2
    basis=rng.normal(size=(N,3))
    def ease(t):
        v=np.clip(t,0,1);return v*v*(3-2*v)
    def frame(f):
        arrive=ease((f-start)/(143.-start))
        if f>=143:arrive=np.ones(N)
        v=max(0,(f-170)/43)
        far=(v*v*(1.72-.72*min(v,1)))*mult
        t=1-arrive
        a=spin-t*(2.06+.4*slip)+far*2.55
        R=radii*(1+far*.99)
        tx=x+3.02*far
        ty=R*cos(a)
        tz=zc+R*sin(a)+far*(.47+.42*slip)-.54*far*far
        tz=np.maximum(tz,-1.074+.017*sin(8*x))
        pp=np.stack((tx,ty,tz),axis=1)
        pp[:16]=fixed+np.stack((far*2.78,far*(.74*slip-.09),far*(.59+.39*slip)-.49*far*far),axis=1)[:16]
        pp0=np.stack((1.55+.323*cos(source),.33*sin(source),-1.17+.041*sin(source)),axis=1)
        center=pp0+(pp-pp0+offset*ease((f-104)/28))*arrive[:,None]
        center[:,2]+=np.sin(arrive*pi)*(.188+.083*slip)
        size=ease((f-start)*.125)*(1-ease((f-(185+u*9))/(28+3*(mult-.86))))
        size=np.maximum(size,1e-5)
        roll=ang+(arrive-.8)*9*mult+far*4.
        tan=norm(np.stack((np.full(N,.57),-.88*R*sin(a),.88*R*cos(a)+.123),axis=1))
        cross=norm(np.cross(tan,basis));perp=np.cross(tan,cross)
        ax=cross*cos(roll)[:,None]+perp*sin(roll)[:,None]
        q=np.stack([tan,ax,np.cross(tan,ax)],axis=1)*(dims*(r*size)[:,None])[:,:,None]
        buf=[];j=0
        for n,p,fac in data:
            k=j+n
            buf.append((p[None]@q[j:k]+center[j:k,None,:]).reshape(-1,3))
            j=k
        return np.concatenate(buf).astype('<f4')

    frozen = frame(143)
    rest = np.zeros((nv,3),'<f4')
    rest[:,2] = -2.
    def sample(f):
        if f<=95 or f>=225:
            return rest
        if 143<=f<=170:
            return frozen
        return frame(f)
    return sample
