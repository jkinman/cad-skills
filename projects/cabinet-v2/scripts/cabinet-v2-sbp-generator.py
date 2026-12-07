"""
cabinet v2 -- 4x4 sheet, ShopBot SB3 part files.

CUTTER: SpeTool 1/4 in (6.35 mm) COMPRESSION spiral, 1/4 in shank, 1 in cutting
length, 2 flute (ASIN B09DTSXTRD).  Same diameter as the straight bit the
earlier side-a / side-b files were written for, so every offset and wall
position is unchanged -- only the depth strategy and feeds differ.

The dados (5.1 deep) and rail rabbets (6.35 deep) are far shallower than the
bit's compression point, so only the upcut tip is ever in the material there:
the downcut half does nothing and some top-face fuzz on the dado shoulders is
expected.  They are cut in ONE pass so the top edge is only touched once.  The
through profiles engage both halves of the flute and come out clean.

Feeds: 15000 rpm, 1.8 in/s XY (108 ipm), 0.4 in/s Z -> chipload 0.0036 in.
"""
import math
import os
MM=25.4; R=3.175
XY=1.8; ZF=0.4; RPM=15000; SAFE=0.25

# ---------------- setup A layout (sheet coords, mm) ----------------
# frame l: X=-z+10, Y=y+10, up=+x (inner face)
# frame r: X=z+1210, Y=y+192, up=-x (inner face)
# frame top: X=x+10, Y=y+374, up=+z (rabbet face)
# frame bottom: X=-x+1022, Y=y+374, up=-z (rabbet face)
P_L=[(10,10),(10,141.6089898),(184.4514772,180),(1210,180),(1210,10)]
P_R=[(10,192),(1210,192),(1210,323.6089898),(1035.5485228,362),(10,362)]
P_TOP=[(10,374),(510,374),(510,544),(10,544)]
P_BOT=[(522,374),(1022,374),(1022,508.4038405),(522,508.4038405)]

# dados: xlo,xhi, y_closed, y_open, open_at_edge
D_L=[(261.9,274.6,16.35,180.0,True),(361.9,374.6,16.35,160.0,False),
     (531.9,544.6,16.35,160.0,False),(701.9,714.6,16.35,160.0,False),
     (884.6,897.3,16.35,180.0,True)]
D_R=[(322.7,335.4,198.35,362.0,True),(505.4,518.1,198.35,342.0,False),
     (675.4,688.1,198.35,342.0,False),(845.4,858.1,198.35,342.0,False),
     (945.4,958.1,198.35,362.0,True)]
# rabbets: x0,x1, y0,y1 (y0..y1 is the 6.35 band)
RB_TOP=(16.35,503.65,374.0,380.35)
RB_BOT=(528.35,1015.65,374.0,380.35)
# setup B (flipped): Y' = 1220-Y
def flipY(p): return (p[0],1220.0-p[1])
PB_L=[flipY(p) for p in P_L]; PB_R=[flipY(p) for p in P_R]
PB_T=[flipY(p) for p in P_TOP]; PB_B=[flipY(p) for p in P_BOT]
# panel rabbets in setup A: y 10..16.35 / 192..198.35, x 16.35..1203.65 -> flipped
RB_PL=(16.35,1203.65,1220-16.35,1220-10.0)
RB_PR=(16.35,1203.65,1220-198.35,1220-192.0)

def area(p): return 0.5*sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))
def offset_out(poly,r):
    if area(poly)<0: poly=poly[::-1]
    n=len(poly); ls=[]
    for i in range(n):
        x1,y1=poly[i]; x2,y2=poly[(i+1)%n]; dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy)
        nx,ny=dy/L,-dx/L; ls.append(((x1+nx*r,y1+ny*r),(x2+nx*r,y2+ny*r)))
    o=[]
    for i in range(n):
        (ax,ay),(bx,by)=ls[i-1]; (cx,cy),(dx_,dy_)=ls[i]
        d1=(bx-ax,by-ay); d2=(dx_-cx,dy_-cy); den=d1[0]*d2[1]-d1[1]*d2[0]
        if abs(den)<1e-12: o.append((cx,cy)); continue
        t=((cx-ax)*d2[1]-(cy-ay)*d2[0])/den; o.append((ax+t*d1[0],ay+t*d1[1]))
    return o

def inch(v): return v/MM
def f(v): return f"{v/MM:.4f}"
HDR_A=["' cabinet v2 -- 4x4 sheet, SETUP A (dados + rail rabbets)",
       "' ShopBot SB3 part file -- ALL COORDINATES IN INCHES",
       "' Sheet 1220 x 1220 mm. X0Y0 = sheet lower-left. Z0 = top of stock.",
       "' Cutter 1/4 in COMPRESSION spiral (SpeTool B09DTSXTRD, 6.35 mm, 2 flute).",
       f"' Spindle {RPM} rpm. Feeds {XY} in/s XY, {ZF} in/s Z (chipload 0.0036 in).",
       "' RUN: dados in both side panels (5.1 deep), rabbet along the back edge of both rails (6.35 deep).",
       "' Both side panels have their DADO face up. Both rails have their RABBET face up.",
       "' Dados/rabbets are cut in ONE full-depth pass. The bit is shallower than its",
       "' compression point here, so only the upcut tip is working: some fuzz on the",
       "' dado shoulders is expected and does not affect fit.",
       "' SO,1,1 / SO,1,0 = spindle output 1. Air-cut first."]
HDR_B=["' cabinet v2 -- 4x4 sheet, SETUP B (side panel rabbets, then part profiles)",
       "' TURN THE SHEET OVER 180 deg about the horizontal line across its MIDDLE (Y=610),",
       "' not about a front edge: a point at (X,Y) in setup A is now at (X, 1220-Y), X unchanged.",
       "' Re-zero X0Y0 to the same sheet corner and Z on the new top face.",
       "' Cutter 1/4 in COMPRESSION spiral (SpeTool B09DTSXTRD, 6.35 mm, 2 flute).",
       f"' Spindle {RPM} rpm. Feeds {XY} in/s XY, {ZF} in/s Z (chipload 0.0036 in).",
       "' Cuts: back-edge rabbet of both side panels (6.35 deep), then all 4 outlines through.",
       "' Profiles in TWO passes: -6.35 mm rough, then -13.2 mm (0.5 into the spoilboard).",
       "' The full-depth second pass is what lets the downcut half clean the top edge."]

def head(L,h):
    L.extend(h)
    L += ["SA","VS,3.0,1.0",f"MS,{XY},{ZF},0.4,0.2",f"TR,{RPM}","SO,1,1"]

def dado(L,xlo,xhi,ycl,yop,open_edge,name):
    L.append(f"' dado {name} x {xlo:.1f}-{xhi:.1f}  y {ycl:.1f}-{yop:.1f}")
    for xc in (xlo+R, xhi-R):
        if open_edge: y0,y1 = yop+3.0, ycl+R
        else:         y0,y1 = ycl+R, yop-R
        L.append(f"J3,{f(xc)},{f(y0)},{SAFE}")
        for z in (-5.1,):
            L.append(f"M3,{f(xc)},{f(y0)},{f(z)}")
            L.append(f"M2,{f(xc)},{f(y1)}")
            L.append(f"M2,{f(xc)},{f(y0)}")
            L.append(f"JZ,{SAFE}")

def rabbet(L,x0,x1,y0,y1,name):
    yc=(y0+y1)/2
    L.append(f"' rabbet {name} x {x0:.1f}-{x1:.1f}  y {y0:.1f}-{y1:.1f}")
    a,b=x0+R,x1-R
    L.append(f"J3,{f(a)},{f(yc)},{SAFE}")
    for z in (-6.35,):
        L.append(f"M3,{f(a)},{f(yc)},{f(z)}")
        L.append(f"M2,{f(b)},{f(yc)}")
        L.append(f"M2,{f(a)},{f(yc)}")
        L.append(f"JZ,{SAFE}")

# ---------- setup A ----------
A=[]; head(A,HDR_A)
for nm,lst in (("frame l",D_L),("frame r",D_R)):
    A.append(f"' --- {nm} dados ---")
    for d in lst: dado(A,*d,nm)
for nm,rb in (("frame top",RB_TOP),("frame bottom",RB_BOT)):
    A.append(f"' --- {nm} rabbet ---"); rabbet(A,*rb,nm)
A += ["SO,1,0","J3,0.0000,0.0000,1.0000","END"]

# ---------- setup B ----------
B=[]; head(B,HDR_B)
for nm,rb in (("frame l",RB_PL),("frame r",RB_PR)):
    B.append(f"' --- {nm} back rabbet ---"); rabbet(B,*rb,nm)
parts=[("frame l",PB_L),("frame r",PB_R),("frame top",PB_T),("frame bottom",PB_B)]
for nm,p in parts:
    off=offset_out([(x,y) for x,y in p],R)
    path=off[::-1]; x0,y0=path[0]
    B.append(f"' --- {nm} profile ---")
    B.append(f"J3,{f(x0)},{f(y0)},{SAFE}")
    for z in (-6.35,-13.2):
        B.append(f"M3,{f(x0)},{f(y0)},{f(z)}")
        for q in path[1:]: B.append(f"M2,{f(q[0])},{f(q[1])}")
        B.append(f"M2,{f(x0)},{f(y0)}")
        B.append(f"JZ,{SAFE}")
B += ["SO,1,0","J3,0.0000,0.0000,1.0000","END"]

for path,L in ((os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cnc", "cabinet-v2-4x4-side-a-comp.sbp"),A),
               (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cnc", "cabinet-v2-4x4-side-b-comp.sbp"),B)):
    open(path,"w").write("\n".join(L)+"\n"); print("wrote",path,len(L),"lines")

# ------------- validation -------------
def segs(L, cut_only=True):
    pts=[]
    for s in L:
        pre=("M2,","M3,") if cut_only else ("M2,","M3,","J3,")
        if s.startswith(pre):
            v=s.split(","); pts.append((float(v[1])*MM,float(v[2])*MM))
    return pts
for nm,L in (("A",A),("B",B)):
    p=segs(L); xs=[q[0] for q in p]; ys=[q[1] for q in p]
    print(f"setup {nm}: x {min(xs):.1f}..{max(xs):.1f}  y {min(ys):.1f}..{max(ys):.1f}  ({len(p)} moves)")
    assert min(xs)>0 and max(xs)<1220 and min(ys)>0 and max(ys)<1220, "off sheet"
# clearance between the 4 profile toolpaths
off=[offset_out(p,R) for _,p in parts]
import itertools
for (n1,a),(n2,b) in itertools.combinations(list(zip([n for n,_ in parts],off)),2):
    d=min(math.hypot(p[0]-q[0],p[1]-q[1]) for p in a for q in b)
    print(f"  profile clearance {n1}/{n2}: {d:.1f} mm")
    assert d>1.0
# dados / rabbet fits
for nm,lst in (("L",D_L),("R",D_R)):
    for (xlo,xhi,ycl,yop,oe) in lst:
        assert xhi-xlo-2*R>-1e-6 and (yop-R)-(ycl+R)>1
print("feature checks OK")
