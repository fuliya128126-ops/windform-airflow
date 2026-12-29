"""World-space deterministic spray. Python + NumPy. 1 BU = 100 mm."""
import numpy as np
from numpy import sin,cos,exp,log,sqrt,pi
def _spray_channels():
    import math
    import numpy as np
    def globe(lon,lats):
        vs=[(0.,0.,-1.)];fs=[]
        for i,t in enumerate(lats):
            for j in range(lon):
                a=(j+(.5 if i%2 else 0))*math.tau/lon
                vs.append((math.cos(a)*math.cos(t),math.sin(a)*math.cos(t),math.sin(t)))
        last=len(vs);vs.append((0.,0.,1.))
        for i in range(len(lats)):
            k=1+i*lon
            for j in range(lon):
                u=k+j;v=k+(j+1)%lon
                if i==0:fs.append((0,v,u))
                if i==len(lats)-1:fs.append((u,v,last))
                if i:
                    u0=u-lon;v0=v-lon
                    if i%2:fs.extend(((u0,v0,u),(v0,v,u)))
                    else:fs.extend(((u0,v0,v),(u0,v,u)))
        return np.array(vs,dtype='f'),np.array(fs,dtype='i')
    h=math.atan(.5)
    return [(2,*globe(10,[-1.04,-.52,0,.52,1.04])),(164,*globe(8,[-.75,0,.75])),
            (416,*globe(5,[-h,h])),(1430,*globe(4,[0.]))]
channels=_spray_channels()
rng=np.random.default_rng(4676054)
N=sum(c for c,_,_ in channels)
A=np.array([1.507,0.,-1.22]);g=98.1
G=np.repeat(np.arange(4),[x[0] for x in channels]);indices=np.arange(N)
rand=rng.random
def smooth(x):
    a=np.clip(x,0,1)
    return a*a*(3-2*a)
F=240
center=np.zeros((F,N,3),dtype='f')
center[:]=[1.507,0.,-1.54]
shapes=np.zeros((F,N,3),dtype='f')
diameter=np.zeros((F,N),dtype='f')
travel=np.zeros((F,N,3),dtype='f')
# Closed-form path for dV/dt=k*(V_air-V)-g*Z. First solve for launch velocity
# and arc duration from target height given the linear drag integral over the flight.
def arc(ix,birth,life,H,eta,source,init,flow,radius,end=None):
    m=len(ix);B=-np.expm1(-eta)
    peak=log(eta/B)/eta
    norm=(-np.expm1(-eta*peak)/B-peak)
    rt=sqrt(H*eta/(g*norm))
    if end is not None:
        init=flow+((end-source)/rt[:,None]-flow)*(eta/B)[:,None]
    for i in range(0,int(life.max())+1):
        valid=i<=life
        j=ix[valid];k=birth[valid]+i-1
        t=np.minimum(i/life,1.)
        ease=-np.expm1(-eta*t)
        move=(init-flow)*(rt*ease/eta)[:,None]+flow*(rt*t)[:,None]
        z=H*(ease/B-t)/norm
        loc=np.column_stack((source+move,z))
        vel=np.column_stack((flow+(init-flow)*(1-ease)[:,None],H*(eta*(1-ease)/B-1)/(norm*rt)))
        mag=np.linalg.norm(vel,axis=-1)
        direction=vel/mag[:,None].clip(.0001)
        thin=1+np.minimum(mag*.042,.46)+np.where(G[ix]==3,.25,0.)+.054*sin(12*t+ix*.29)
        d=radius*(.91+.087*cos(15*t+ix*.41))
        center[k,j]=loc[valid]+A;travel[k,j]=direction[valid]
        diameter[k,j]=d[valid];shapes[k,j]=np.column_stack((thin**-.5,thin**-.5,thin))[valid]
    # Neighbour samples are deliberately below the surface to avoid blur streaks.
    center[birth-2,ix,:2]=center[birth-1,ix,:2]
    center[birth+life,ix,:2]=center[birth+life-1,ix,:2]
# Exactly two larger droplets persist for the delayed circular ripples.
arc(np.array([0,1]),np.array([184,196]),np.array([22,27]),np.array([.705,.866]),np.array([.51,.59]),
    np.array([[.08,-.375],[.023,.339]]),None,np.array([[1.6,.1],[.7,.03]]),np.array([.01945,.0198]),
    np.array([[.363,-.18],[-.277,.21]]))
# Wind lifts sheets from directional lobes of the evolving crest.
birth=(92+np.floor(1+rand(N)**1.55*10)).astype('i');birth[:2]=300
for loop in range(11):
    ix=indices[birth<198]
    if not len(ix):break
    m=len(ix);b=birth[ix];u=G[ix];q=b-92
    amp=1-smooth((b-176)/24.)
    crest=(1+.21*exp(-((q-8)/6)**2))*(.25+.75*amp)
    radius=np.where(u==1,.007+.012*rand(m)**1.5,np.where(u==2,.0038+.0042*rand(m),.001+.0028*rand(m)**1.8))
    radius*=(.57+.43*amp)*np.where(u==1,.54,np.where(u==2,.56,.58))
    v=rand(m);h=(.052+.415*v**2.05)*crest
    h=np.where(u==1,h*1.25,h)
    h=np.where((v>.953)&(u<3),(.58+.28*rand(m))*crest,h)
    h=np.clip(h,.025,.923)
    eta=np.where(u==1,.42+rand(m)*.29,np.where(u==2,.61+rand(m)*.48,1.23+rand(m)*1.4))
    life=np.rint(6+np.sqrt(h)*11+rand(m)*5+np.where(u==3,3,0)).astype('i')
    if loop:life=np.minimum(life,204-b)
    # Wind-scoured crest is elliptical. Follow the impact mesh's corrugation.
    random_angle=(rand(m)*2-1)*pi
    sector=rng.choice(np.array([-2.38,-1.47,-1.04,-.438,.039,.44,1.092,1.52,2.52]),size=m,p=[.035,.105,.175,.11,.15,.125,.163,.10,.037])
    a=np.where(rand(m)<.14,random_angle,sector+rng.normal(0,.133,m)+.19*sin(.25*b+sector*2.3))
    phase=.32*q
    arm=1+.22*cos(a)+.026*sin(3*a+phase*.6)+.017*cos(6*a-phase*.44)+.009*sin(11*a+phase*.57)
    ang=1+.072*sin(3*a-.9*phase)+.041*sin(8*a+.68*phase)+.009*sin(20*a+phase)
    r=(.33+.069*smooth(q/16)+.024*sin(.56*phase))*ang*arm+rng.normal(.026,.026,m)
    site=np.column_stack((r*cos(a),r*sin(a)))
    theta=a+rng.normal(0,.23,m)
    speed=(.65+rand(m)*3.4)*(1+np.where(u==3,.3,0.))
    launch=np.column_stack((speed*cos(theta)+.58,speed*sin(theta)))*crest[:,None]
    air=np.column_stack((np.where(u==3,5.15,3.25)*(.79+.53*rand(m)),1.35*sin(a)+rng.normal(0,.33,m)))*amp[:,None]
    # Downstream bias in the moving air, strongest at high crown velocities.
    tilt=.93+1.32*smooth(h/.65)
    launch[:,0]+=(tilt+.34)*amp
    air[:,0]+=(tilt+1.12)*amp
    ok=(loop==0)|(rand(m)<(.13+.87*amp))
    arc(ix[ok],b[ok],life[ok],h[ok],eta[ok],site[ok],launch[ok],air[ok],radius[ok])
    birth[ix]+=life+rng.integers(3,7,m)
# Suppress all geometry during dormancy by retaining sub-surface micro tetrahedra.
travel[diameter==0]=[0,0,1]
shapes[diameter==0]=1
diameter[diameter==0]=.000001
def matrix(i):
    z=travel[i];aux=np.where((abs(z[:,2])>.85)[:,None],np.array([1.,0,0]),np.array([0.,0,1.]))
    x=np.cross(aux,z);x/=np.linalg.norm(x,axis=1)[:,None].clip(.00001)
    y=np.cross(z,x)
    return np.stack((x,y,z),1)*(shapes[i]*diameter[i,:,None])[:,:,None]
def frame(i):
    rot=matrix(i);data=[];first=0
    for j,(count,profile,faces) in enumerate(channels):
        stop=first+count
        pts=profile[None]@rot[first:stop]+center[i,first:stop,None,:]
        data.append(pts.reshape(-1,3));first=stop
    return np.concatenate(data).astype('<f4')
assert np.allclose(center[205,0],[1.870,-.18,-1.22]) and np.allclose(center[222,1],[1.230,.21,-1.22])
assert np.all((center[204:,2:,2]<-1.22))
assert np.all(center[223:,:,2]<-1.22)
