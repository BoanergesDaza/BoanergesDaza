"""Physics-informed network for a propped cantilever under a triangular load.

u'''' = x, u(0)=u'(0)=0, u(1)=u''(1)=0. No solution data is used in training. Needs numpy.
"""
import numpy as np
H=10
def td(z):
    t=np.tanh(z); s=1-t*t
    return [t,s,-2*t*s,s*(6*t*t-2),s*t*(16-24*t*t),s*(16-120*t*t+120*t**4)]
exact=lambda x:x**5/120-.0375*x**3+(7/240)*x**2
xp=np.linspace(0,1,40); SC=200.0   # network learns 200*u
def run(seed,N=30000,lr0=.02):
    rng=np.random.default_rng(seed)
    p=np.concatenate([rng.normal(0,2,H),rng.uniform(-2,2,H),rng.normal(0,.3,H)])
    m=v=0; hist=[]
    terms=[(xp,4,SC*xp,1/SC**2*20),(np.array([0.]),0,0,100),(np.array([0.]),1,0,10),(np.array([1.]),0,0,100),(np.array([1.]),2,0,1)]
    xt=np.linspace(0,1,101)
    for it in range(1,N+1):
        w,b,a=p[:H],p[H:2*H],p[2*H:]; g=np.zeros_like(p); total=0
        for x,k,target,lam in terms:
            d=td(np.outer(x,w)+b); r=(d[k]*w**k)@a-target; total+=lam*np.mean(r*r); c=2*lam*r/len(r)
            dz=d[k+1]*w**k
            gw=((c@(dz*x[:,None]))+(k*w**(k-1)*(c@d[k]) if k else 0))*a
            g+=np.concatenate([gw,(c@dz)*a,c@(d[k]*w**k)])
        lr=1e-5+.5*lr0*(1+np.cos(np.pi*it/N))
        m=.9*m+.1*g; v=.999*v+.001*g*g
        p-=lr*(m/(1-.9**it))/(np.sqrt(v/(1-.999**it))+1e-8)
        if it==1 or it%100==0:
            u=(td(np.outer(xt,p[:H])+p[H:2*H])[0]@p[2*H:])/SC
            hist.append((it,total,np.linalg.norm(u-exact(xt))/np.linalg.norm(exact(xt))))
    return p,hist
