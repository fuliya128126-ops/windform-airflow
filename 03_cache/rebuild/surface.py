"""Radial surface. motion(k) returns world-space points for an unretimed frame."""
import numpy as np
from numpy import sin,cos,pi,exp,sqrt
N=336;M=296
u=np.linspace(0,1,M,dtype='f')[:,None];t=np.arange(N,dtype='f')[None,:]*(2*pi/N)
r=.0002+1.8*u+1.48*u*u+2.09*u**6+50*u**46
c=cos(t);d=sin(t)
x=r*c;y=r*d
# Keep scalar factors in one-element arrays to retain their float64 dtype.
# This gives the same promotion on NumPy 1.26 and 2.2.
def fall(x):return np.atleast_1d(exp(-x*x))
def smooth(t):
    z=np.clip(t,0,1)
    return z*z*(3-2*z)
def intensity(t):
    return smooth((t-91)/9.)*(1-smooth((t-180)/22.))
def drop(u,v,k,f):
    delta=f-k
    if delta<0:return 0
    rp=sqrt((x-u)**2+(y-v)**2)
    return (.088*fall((delta-2)/2.2)*fall(rp/.042)-.029*fall(delta/2.5)*fall(rp/.096)+.025*fall((rp-.043*delta)/(.08+.008*delta))*cos(47*rp-2.06*delta)*np.atleast_1d(exp(-.057*delta)))
def motion(f):
    a=np.atleast_1d(intensity(f));q=f-92
    t1=max(0,q);phase=.32*t1
    arm=1+.22*c
    rr=r/(arm+.026*sin(3*t+phase*.6)+.017*cos(6*t-phase*.44)+.009*sin(11*t+phase*.57))
    ang=1+.072*sin(3*t-.9*phase)+.041*sin(8*t+.68*phase)+.009*sin(20*t+phase)
    shore=np.atleast_1d(.33+.069*smooth(q/16)+.024*sin(.56*phase))*ang
    amp=a*(1+.24*fall((q-11)/5.4)+.10*sin(.57*phase))
    z0=.002*sin(x*3+f*.038)*cos(y*3.9-f*.031)+.0026*sin(x*3.7+y*1.83+f*.02)
    z=z0+.001*cos(x*5.8-y*1.03+f*.017)
    if f>91:
        A=intensity(f-rr/.075)
        distorted=rr+.014*sin(7*t+4.5*rr+phase*.19)+.0097*sin(4*t-5.9*rr-.26*phase)
        front=(q*.073-distorted)
        z+=-.112*a*fall(rr/.331)
        strike=.070*amp*(.98+.31*c+.27*sin(3*t-phase*.74)+.14*sin(t*7+phase*.7)+.104*sin(t*23+phase*1.75))
        ridge=fall((rr-shore)/(.137+.012*sin(4*t+phase)))
        z+=strike*ridge
        # wind-sheared combing and droplets on the downstream rim
        B=cos(9*t+sin(7*t)+1.37*phase+.6*sin(24*t-.7*phase))*.5+.5
        z+=.062*amp*B**5*fall((rr-shore-.019)/.048)*(.81+.47*c)
        z+=.021*fall((rr-shore-.015)/.09)*amp*(.5+.5*sin(t*37-1.37*phase+sin(t*14)))**3
        band=smooth((rr-.33)/.18)
        z+=band*.59*exp(-.77*rr)*(.044*fall(front/.217)*sin(16.5*front+.58)+A*(.053*sin(distorted*16.3-.279*q+.5*sin(2*t-q*.077))+.032*sin(distorted*25.6-.515*q+.36*sin(7*t+phase*.86))+.011*sin(47*distorted-.86*q)))
        z+=.005*sin(42*r-.46*q+sin(12*t))*A*exp(-1.56*rr)*sin(21*t+phase)
        z+=.0065*sin(32*x-.64*q+cos(8*y+phase*.2))*sin(24*y+.22*q+cos(6*x))*fall((r-.56)/.46)*a
        z+=.028*fall((q-8)/4)*fall((rr-.583)/.076)
        # long low swells refract the engine reflection
        z+=.013*exp(-.31*r)*A*sin(10.6*r-.236*q+cos(3*t+.47*r))*smooth((r-.26)/.67)
        z+=drop(.363,-.18,206,f)+drop(-.277,.21,223,f)
    pts=np.stack((x+1.507,y,z-1.22),axis=2).astype('<f4')
    return pts
