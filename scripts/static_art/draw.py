"""Draws the three figures that never change: beam, network and training. Needs numpy and matplotlib."""
import io, re
from pathlib import Path
import numpy as np, matplotlib; matplotlib.use("Agg")
from matplotlib import pyplot as plt
import pinn
plt.rcParams.update({"svg.fonttype": "path", "mathtext.fontset": "cm", "svg.hashsalt": "readme"})
OUT = Path(__file__).resolve().parents[2] / "assets" / "readme"
BG,LINE,FG,MUTED,STEEL,AMBER,CYAN,ROSE="#161b22","#30363d","#e6edf3","#9aa4af","#7d8fa6","#f2b84b","#58c4dc","#e5748a"
p,hist=pinn.run(0); hist=np.array(hist); H=pinn.H
w,b,a=p[:H],p[H:2*H],p[2*H:]
x=np.linspace(0,1,101); ders=pinn.td(np.outer(x,w)+b)
u=ders[0]@a/pinn.SC; M=-(ders[2]*w**2)@a/pinn.SC
ux=pinn.exact(x); Mx=-(x**3/6-6*.0375*x+2*7/240)
def T(x,y,s,size=22,fill=FG,wt=400,a="start"): return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{wt}" text-anchor="{a}">{s}</text>'
def L(x1,y1,x2,y2,c=STEEL,wd=1.4,ex=""): return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{wd:.2f}" {ex}/>'
def P(xs,ys,c,wd=2.2,ex=""): return f'<polyline fill="none" stroke="{c}" stroke-width="{wd}" {ex} points="'+" ".join(f"{i:.1f},{j:.1f}" for i,j in zip(xs,ys))+'"/>'
def R(x,y,wd,h,fill,stroke="none",ex=""): return f'<rect x="{x:.1f}" y="{y:.1f}" width="{wd:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" {ex}/>'
n=[0]
def tex(s,x,y,size=22,color=FG,anchor="middle"):
    n[0]+=1; f=plt.figure(figsize=(.1,.1)); f.text(0,0,f"${s}$",fontsize=size,color=color)
    o=io.BytesIO(); f.savefig(o,format="svg",bbox_inches="tight",pad_inches=.01,transparent=True,metadata={"Date":None}); plt.close(f)
    s=o.getvalue().decode(); s=s[s.index("<svg"):]
    wd,h=(float(re.search(k+r'="([\d.]+)pt"',s)[1]) for k in ("width","height"))
    u_=f"t{n[0]}_"; s=s.replace('id="',f'id="{u_}').replace('href="#',f'href="#{u_}').replace('url(#',f'url(#{u_}')
    x0=x-wd/2 if anchor=="middle" else x
    return re.sub(r'<svg[^>]*?viewBox="([^"]+)"[^>]*>',lambda m:f'<svg x="{x0:.1f}" y="{y:.1f}" width="{wd:.1f}" height="{h:.1f}" viewBox="{m[1]}">',s,count=1)
TITLES={"beam":"Propped cantilever: deflection and bending moment, network against exact solution","network":"The trained network: ten tanh neurons and their weights","training":"Training loss and error against the exact solution"}
def save(name,H_,body,css=""):
    (OUT/(name+".svg")).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="600" height="{H_}" viewBox="0 0 600 {H_}" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif"><title>{TITLES[name]}</title><style>{css}</style>'
      +R(.5,.5,599,H_-1,BG,LINE,'rx="12"')+"".join(body)+"</svg>")
X=lambda s:70+460*s

# 1 beam: problem, deflection, moment
o=[T(24,40,"1 · The problem",26,wt=700),T(24,70,"Propped cantilever, triangular load",22,MUTED)]
o+=[L(X(0),160,X(1),105,AMBER,1.8)]
for i in range(1,11):
    s=i/10; top=160-55*s; o+=[L(X(s),top,X(s),158,AMBER,1.6),f'<path d="M{X(s)-5} 151 L{X(s)} 161 L{X(s)+5} 151" fill="none" stroke="{AMBER}" stroke-width="1.6"/>']
o+=[T(X(1),96,"q(x) = q₀x/L",22,AMBER,a="end"),R(X(0),164,460,20,"#2b3441",STEEL),L(X(0),140,X(0),210,STEEL,3)]
o+=[L(X(0),140+k*12,X(0)-12,150+k*12,STEEL,1.4) for k in range(6)]
o+=[f'<path d="M{X(1)} 186 l-14 22 h28 z" fill="none" stroke="{STEEL}" stroke-width="2"/>',L(X(1)-22,215,X(1)+22,215)]
def chart(y0,h,net,ex,title,scale,flip,color):
    vals=np.concatenate([net,ex]); lo,hi=vals.min(),vals.max(); lo,hi=min(lo,0),max(hi,0)
    Y=lambda v:y0+((v-lo) if flip else (hi-v))/(hi-lo)*h
    return [T(24,y0-22,title,22,FG,600),L(X(0),Y(0),X(1),Y(0),MUTED,1),P(X(x),Y(ex),FG,7,'opacity=".28"'),P(X(x),Y(net),color,2.4)],Y
c,Y=chart(280,90,u,ux,"Deflection  u(x)",1,True,CYAN); o+=c
i=int(np.argmax(ux)); o+=[f'<circle cx="{X(x[i])}" cy="{Y(u[i])}" r="5" fill="{CYAN}"/>',T(X(x[i]),Y(u[i])+30,f"max {u[i]:.5f} q₀L⁴/EI",22,CYAN,a="middle")]
c,Y=chart(470,100,M,Mx,"Bending moment  M(x)",1,False,ROSE); o+=c
o+=[T(X(0)+28,Y(M[0])+6,f"{M[0]:.4f} q₀L² at the wall",22,ROSE),
    L(40,615,76,615,CYAN,3),T(84,622,"network",22,MUTED),L(200,615,236,615,FG,7,'opacity=".28"'),T(244,622,"exact solution",22,MUTED)]
save("beam",645,o)

# 2 network: the trained weights
ys=[150+i*62 for i in range(H)]; mid=(ys[0]+ys[-1])/2
o=[T(24,40,"2 · The network that solves it",26,wt=700),T(24,70,"10 tanh neurons · real trained weights",22,MUTED),
   T(70,112,"input",22,MUTED,a="middle"),T(300,112,"what each learned",22,MUTED,a="middle"),T(525,112,"output",22,MUTED,a="middle")]
wm,am=np.abs(w).max(),np.abs(a).max()
for i,y in enumerate(ys):
    for (x1,y1,x2,y2,val,m_) in ((94,mid,252,y,w[i],wm),(348,y,500,mid,a[i],am)):
        col=CYAN if val>=0 else ROSE; wd=1+5*abs(val)/m_
        o+=[L(x1,y1,x2,y2,col,wd,'opacity=".55"'),L(x1,y1,x2,y2,"#fff",2,f'class="f" style="animation-delay:{(0 if x1<200 else 1)+i*.07:.2f}s"')]
for i,y in enumerate(ys):
    z=np.tanh(np.outer(x,[w[i]])+b[i]).ravel(); zz=(z-z.mean())/max(np.ptp(z),1e-9)
    o+=[R(252,y-26,96,52,"#21262d",STEEL,'rx="26" stroke-width="1.5"'),L(266,y,334,y,LINE,1),P(266+68*x,y-zz*32,AMBER,2.6)]
for cx,lab in ((70,"x"),(525,"û")):
    o+=[f'<circle cx="{cx}" cy="{mid}" r="27" fill="#21262d" stroke="{CYAN}" stroke-width="2.5"/>',T(cx,mid+9,lab,28,a="middle")]
end=ys[-1]+60
o+=[tex(r"\hat{u}(x)=\sum_{j=1}^{10}a_j\,\tanh(w_jx+b_j)",300,end,22),
    L(40,end+88,76,end+88,CYAN,4),T(84,end+95,"positive weight",22,MUTED),L(320,end+88,356,end+88,ROSE,4),T(364,end+95,"negative",22,MUTED),
    T(24,end+132,"Thicker link = larger weight",22,MUTED)]
save("network",end+155,o,".f{stroke-dasharray:4 200;stroke-dashoffset:204;opacity:.9;animation:f 2.4s linear infinite}@keyframes f{to{stroke-dashoffset:0}}@media (prefers-reduced-motion:reduce){.f{display:none}}")

# 3 training
o=[T(24,40,"3 · How it learns",26,wt=700),T(24,70,"No solution data: only physics and supports",22,MUTED),
   tex(r"\mathcal{L}=\mathcal{L}_{PDE}+\mathcal{L}_{BC}",300,90,22),
   tex(r"\mathcal{L}_{PDE}=\frac{1}{N}\sum_i\left(EI\,\hat{u}''''(x_i)-q(x_i)\right)^2",300,126,20),
   tex(r"\theta\leftarrow\theta-\eta\,\nabla_\theta\mathcal{L}",300,205,22)]
it,loss,err=hist[:,0],hist[:,1],hist[:,2]
def logchart(y0,vals,label,color):
    l=np.log10(vals); lo,hi=np.floor(l.min()),np.ceil(l.max()); Y=lambda v:y0+(hi-v)/(hi-lo)*120; X_=90+480*it/it[-1]
    s=[T(24,y0-18,label,22,color,600)]
    for t in range(int(lo),int(hi)+1,max(1,int((hi-lo)//3))): s+=[L(90,Y(t),570,Y(t),LINE,1),T(80,Y(t)+7,f"10<tspan dy='-8' font-size='15'>{t}</tspan>",20,MUTED,a="end")]
    return s+[P(X_,Y(l),color,2.2)]
o+=logchart(290,loss,"Training loss",CYAN)+logchart(470,err,"Error vs exact solution",AMBER)
o+=[T(90,620,"0",20,MUTED),T(570,620,"30 000 iterations",20,MUTED,a="end"),T(300,660,f"Final error: {err[-1]*100:.3f} %",26,FG,700,"middle")]
save("training",690,o)

