"""AAT / millimetres. CadQuery 2.7.  python aat.py [output_folder]
Coordinates: +X right, -Y towards aerials, +Z upward. Parts exported flat;
assembly uses installed transformations. Unconfirmed inputs in PARAMETERS.
"""
import cadquery as cq
from math import *
import sys, os, csv, struct, json, collections
from pathlib import Path
from itertools import product
out=Path(sys.argv[1] if len(sys.argv)>1 else 'AAT')
for d in ('STL','STEP','FIT','CAD'): (out/d).mkdir(parents=True,exist_ok=True)
# PARAMETERS / provisional, check physical parts before printing
RACE=42.; BALL=8.; PLAY=.12; IP=56.; OP=108.; IN=6; ON=8; IDR=4.5; ODR=4.5
P57=47.14; D57=39.; HO57=5.5; P42=31.; D42=23.
JPCD=37.; JHOLE=5.4; JN=4
SEAT=22.10; SHAFT=8.15
PANEL=320.; ARM=PANEL/2+46.5
H=164.; ZW=35.; ZDECK=ZW+18+14; Z=ZDECK+12
def dist(p,n,L):
    d=(n-20)*p/(2*pi)
    a,b=d,2*L
    for _ in range(60):
        c=(a+b)/2
        if 2*sqrt(c*c-d*d)+(n+20)*p/2+2*d*asin(d/c)>L:b=c
        else:a=c
    return (a+b)/2
CY=dist(5,80,500); CP=dist(3,40,330); M=H-CP
print('Pitch distances',CY,CP,flush=True)
W=cq.Workplane
def box(x,y,z,a,b,h,r=0):
    s=W('XY',origin=(x,y,z)).box(a,b,h,centered=(True,True,False))
    return s.edges('|Z').fillet(r) if r else s
def cyl(x,y,z,d,h):return W('XY',origin=(x,y,z)).circle(d/2).extrude(h)
def slot(x,y,z,w,move,h,ang=0):
    return W('XY',origin=(x,y,z)).slot2D(w+move,w,ang).extrude(h) if move else cyl(x,y,z,w,h)
def circlepts(n,d,phase=0):
    return [(d/2*cos(radians(phase+360*i/n)),d/2*sin(radians(phase+360*i/n))) for i in range(n)]
def cut(s,pts,d,z=-1,h=100,m=0,ang=0):
    if pts:s=s.cut(cq.Compound.makeCompound([slot(x,y,z,d,m,h,ang).val() for x,y in pts]))
    return s
def ring(od,id,h):return cyl(0,0,0,od,h).cut(cyl(0,0,-1,id,h+2))
def orient(s,axis,xyz):
    if axis=='L0':s=s.rotate((0,0,0),(0,0,1),180)
    if axis=='low':s=s.rotate((0,0,0),(1,1,1),120).mirror('XY')
    if axis=='R':s=s.rotate((0,0,0),(1,1,1),120)
    if axis=='L':s=s.rotate((0,0,0),(1,1,1),120).mirror('YZ')
    if axis=='B':s=s.rotate((0,0,0),(1,0,0),90)
    if axis=='flip':s=s.rotate((0,0,0),(1,0,0),180)
    return s.translate(xyz)
def meshcheck(fn):
    edges=collections.Counter();vol=0
    with open(fn,'rb') as f:
        f.read(80);n=struct.unpack('<I',f.read(4))[0]
        for i in range(n):
            t=struct.unpack('<12fH',f.read(50));a,b,c=t[3:6],t[6:9],t[9:12]
            for u,v in ((a,b),(b,c),(c,a)):edges[(u,v)]+=1
            vol+=sum(a[j]*(b[j-2]*c[j-1]-b[j-1]*c[j-2]) for j in range(3))/6
    assert vol>0 and all(k==1 and u!=v and edges[v,u]==1 for (u,v),k in edges.items()),fn
    return n
assy=cq.Assembly(name='AAT'); shapes=[]; records=[]
colors=['#294960','#267C80','#E28B42','#536F83','#B2BFC9','#272F3C','#F2BB69']
def add(s,name,c=0):
    t=s.val();assy.add(t,name=name,color=cq.Color(*[int(colors[c][k:k+2],16)/255 for k in (1,3,5)]))
    shapes.append((name,t,c))
    if os.getenv('AAT_PREVIEW'):
        Path('preview').mkdir(exist_ok=True)
        t.exportBrep('preview/'+name+'_'+str(c)+'.brep')
def save(name,zh,s,places=None,c=0,remark=''):
    s=s.clean();b=s.val().BoundingBox()
    assert s.val().isValid() and len(s.val().Solids())==1,name
    print(name,flush=True)
    t=s.translate((-(b.xmin+b.xmax)/2,-(b.ymin+b.ymax)/2,-b.zmin))
    fs=out/('STL' if places else 'FIT')/(name+'.stl')
    t.val().exportStl(str(fs),tolerance=.025,angularTolerance=.09,relative=False)
    if name.startswith('Y06'):
        # OCC tessellates the poles with two zero-area facets.
        raw=fs.read_bytes()
        valid=[r for r in (raw[i:i+50] for i in range(84,len(raw),50)) if len(set(r[j:j+12] for j in (12,24,36)))==3]
        fs.write_bytes(raw[:80]+struct.pack('<I',len(valid))+b''.join(valid))
    n=meshcheck(fs)
    cq.exporters.export(t,str(out/('STEP' if places else 'FIT')/(name+'.step')))
    records.append([name,zh,len(places) if places else '试样',*[round(i,2) for i in (b.xlen,b.ylen,b.zlen)],round(s.val().Volume()/1000,2),n,remark])
    if places:
        for i,(axis,pos) in enumerate(places):add(orient(s,axis,pos),name+'_'+str(i+1),c)
def at(z,x=0,y=0):return [('',(x,y,z))]
# Tangent arcs: pitch-line offset, groove depth, root radius, tip blend and tangent.
def htd(p,n,height):
    pl,dep,g,f,an=(.5715,2.16,1.56,.5,7) if p==5 else (.381,1.28,.91,.28,7)
    R=n*p/(2*pi)-pl; a=radians(an); yc=R-dep+g
    beta=a+asin((g+f-yc*sin(a))/(R-f)); half=pi/n
    assert beta<half
    def pt(x,y,t):return (x*cos(t)+y*sin(t),-x*sin(t)+y*cos(t))
    def top(t):return pt(0,R,t)
    def fil(k):return ((R-f)*sin(beta)+f*cos(k),(R-f)*cos(beta)+f*sin(k))
    p1=fil(pi-a); p2=fil((pi-a+pi/2-beta)/2)
    p3=(g*cos(a),yc-g*sin(a))
    q=W('XY').moveTo(*top(-half))
    for j in range(n):
        t=2*half*j
        def tr(p,side=1):return pt(p[0]*side,p[1],t)
        q=(q.threePointArc(top(t-(half+beta)/2),top(t-beta))
             .threePointArc(tr(p2,-1),tr(p1,-1)).lineTo(*tr(p3,-1))
             .threePointArc(tr((0,R-dep)),tr(p3)).lineTo(*tr(p1))
             .threePointArc(tr(p2),top(t+beta)).threePointArc(top(t+(half+beta)/2),top(t+half)))
    return q.close().extrude(height)
# Separate gauges, never use as load-carrying parts
ip=circlepts(IN,IP);op=circlepts(ON,OP,22.5)
jp=circlepts(JN,JPCD,45)
p57=list(product([-P57/2,P57/2],repeat=2))
p42=list(product([-P42/2,P42/2],repeat=2))
save('T01a_Y57','57 电机面板试片',cut(ring(80,D57,1.6),p57,HO57))
save('T01b_Y42','42 电机面板试片',cut(ring(54,D42,1.6),p42,3.5))
save('T02_JCS','俯仰法兰孔位核对',cut(ring(50,8.5,1.6),jp,JHOLE))
a=box(0,0,0,92,32,5,4)
for i,x in enumerate((-30,0,30)):
    a=a.cut(cyl(x,0,-1,22+.1*i,9))
    for j in range(i+1):a=a.cut(cyl(x+j*3-3,-13.5,-1,1.5,9))
save('T03_608','1/2/3 点分别为 Ø22.0 / 22.1 / 22.2',a)
for p,n,bore in [(3,40,24),(5,80,110)]:
    save('T0%d_%dM_%dT'%(4 if p==3 else 5,p,n),'手动包带试齿环',htd(p,n,2.4).cut(cyl(0,0,-1,bore,5)))
# Yaw. Outer race split at ball centres. Central steel flanged 1/4-20 insert from above.
frame=[(CY+i,j) for i in (-26,26) for j in (-38,38)]
base=cyl(0,0,0,128,10).union(box(94,0,0,134,94,10,9))
base=base.cut(box(CY,0,-1,70,62,12,4))
base=cut(cut(base,op,ODR),frame,4.5)
base=base.cut(cyl(0,0,-1,9.9,12)).cut(cyl(0,0,7.8,20.5,4))
# top-exit cable groove to rear
base=base.cut(box(0,41,4,14,60,8,2))
base=base.cut(box(0,22,2,18,11,9,1))
save('Y01_Arca_base','三脚架底座',base,at(0),0,'金属带肩 1/4-20 内牙衬套配钻，槽口朝后')
# Raised 57 face. Slots allow +/- 4 mm
side= cut(box(0,0,0,68,14,9,2),[(-26,0),(26,0)],4.5)
save('Y02_motor_rail','电机垫轨',side,[('',(CY,j,10)) for j in (-38,38)],3)
plate=box(0,0,0,80,90,7,5)
plate=cut(cut(cut(plate,[(x-CY,y) for x,y in frame],4.5),p57,HO57,m=8),[(0,0)],D57,m=8)
save('Y03_Y57_slide','57 张紧板',plate,at(19,CY),1,'方孔距 47.14，轴向带中心从安装面起 18')
# 45-degree opposed V tracks. gap between lips 3 mm
d=BALL/sqrt(2)+PLAY; u=RACE+1.5; v=RACE-1.5
def rev(points):
    return W('XZ').polyline(points).close().revolve(360,(0,0),(0,1))
race=rev([(u,0),(60,0),(60,10),(RACE+d,10),(u,10-d+1.5)])
race=cut(race,op,ODR)
save('Y04_outer_race','上下外圈',race,[('',(0,0,10)),('flip',(0,0,30))],1,'斜槽相对，8×M4 贯通到底板')
# rotor bottom 12, groove centre 20, raised top 35
rotor=rev([(17.5,0),(v,0),(v,8-d+1.5),(RACE-d,8),(v,8+d-1.5),(v,23),(17.5,23)])
rotor=cut(rotor,ip,IDR)
for x,y in ip:rotor=rotor.cut(W('XY',origin=(x,y,-1)).polygon(6,8.52).extrude(4.5))
rotor=rotor.cut(cyl(0,22,-1,6.25,3.15))
save('Y05_inner_race','带螺母窝的回转内圈',rotor,at(12),2,'底面嵌 6 颗 M4 六角螺母，先装后合圈')
nb=floor(pi/asin(BALL/2/RACE))
ball=W('XY').sphere(BALL/2)
save('Y06_ball_mockup','Ø8 试装球',ball,[('',(x,y,20)) for x,y in circlepts(nb,2*RACE)],4,'仅试配，可直接改用同径成品球')
# yaw gear, countersunk socket cap heads on alternating faces
dp=circlepts(6,94); gear=htd(5,80,18)
gear=cut(gear,[(0,0)],35)
gear=cut(cut(gear,ip,4.5),ip,8.6,12.2,7)
gear=cut(cut(gear,dp,4.5),dp,8.6,-1,6)
gear=cut(gear,circlepts(6,93,30),15)
save('Y07_HTD5M_80T','水平 80 齿轮',gear,at(ZW),2,'18 齿面，配 15 宽带，主动轮双挡边导向')
save('Y08_riser','旋转台连接环',cut(ring(112,78,14),dp,4.5),at(ZW+18),3)
# split yaw deck and two bridge plates
bridge=[(x,y) for x in (-56,-16,16,56) for y in (-58,58)]
foot=[(sign*(ARM-k),y) for sign in (-1,1) for k in (16,32) for y in (-37,37)]
edge=ARM+7
s=box(edge/2,0,0,edge,136,12,6).cut(cyl(0,0,-1,35,14))
s=cut(s,[(x,y) for x,y in dp+bridge if x>0],4.5)
s=cut(s,[(x,y) for x,y in foot if x>0],4.6,m=3)
for y in (-23,23):s=cut(s,[(109,y)],21,m=60)
s=cut(s,[(x,y) for x in (74,142) for y in (-47,47)],4,m=14)
save('D01_half_deck','旋转底板半片',s,[('',(0,0,ZDECK)),('L0',(0,0,ZDECK))],0,'两件水平掉头拼合，脚孔可调 ±1.5')
bar=cut(box(0,0,0,132,18,7,4),[(x,0) for x in (-56,-16,16,56)],4.5)
save('D02_bridge','底板跨缝压条',bar,[('',(0,y,Z)) for y in (-58,58)],1)
# Pitch towers. Local u=Y v=Z w=inward from outer face.
def arm(driven):
    a=box(0,39,0,94,78,8,2).union(W('XY').polyline([(-47,60),(47,60),(21,H),(-21,H)]).close().extrude(8))
    a=a.union(cyl(0,H,0,42,20)).union(box(0,5,0,92,10,40))
    for x in (-30,24):
        rib=W('YZ',origin=(x,0,0)).polyline([(9,7),(9,36),(74,8),(74,7)]).close().extrude(6)
        a=a.union(rib)
    a=a.cut(cyl(0,H,-1,17,22)).cut(cyl(0,H,-1,SEAT,8)).cut(cyl(0,H,13,SEAT,8))
    for x in (-37,37):
        for zz in (16,32):
            a=a.cut(W('XZ',origin=(x,11,zz)).circle(2.25).extrude(12))
    if driven:
        a=cut(cut(a,[(x,y+M) for x,y in p42],3.5,m=8,ang=90),[(0,M)],D42,m=8,ang=90)
    else:a=cut(a,[(0,51)],33,m=24,ang=90)
    a=cut(a,[(0,107)],20,m=31,ang=90)
    return a
save('P01_drive_tower','俯仰驱动侧支架',arm(True),[('R',(-ARM,0,Z))],0,'Y42 调节 ±4，2×608')
save('P02_idle_tower','俯仰从动侧支架',arm(False),[('L',(ARM,0,Z))],0,'2×608')
# HTD 3M, clamp screw along local y. Open split to outer edge of gear.
pul=htd(3,40,11).union(cyl(0,0,11,29,12))
pul=pul.cut(cyl(0,0,-1,SHAFT,26)).cut(box(11,0,-1,22,1.3,26))
pul=pul.cut(W('XZ',origin=(9,20,17)).circle(1.7).extrude(40))
pul=pul.cut(W('XZ',origin=(9,19,17)).circle(3.35).extrude(14))
pul=pul.cut(W('XZ',origin=(9,-5,17)).polygon(6,6.65).extrude(15))
save('P03_HTD3M_40T','俯仰 40 齿开口夹轮',pul,[('L',(-ARM-3,0,Z+H))],2,'开缝避开主要受力齿，M3×14 横向夹紧')
# Side ears, flange screw clearance. Board front Y=-34, rear Y=-28
ear=box(1.5,0,0,59,86,8,6).union(box(-23,0,0,10,86,23,2))
ear=cut(cut(ear,jp,JHOLE),[(0,0)],8.7)
for z in (-33,0,33):ear=ear.cut(W('XZ',origin=(-16,z,14.5)).circle(2.25).extrude(14))
save('P04_JCS_ear','俯仰背板侧耳',ear,[('R',(-PANEL/2,0,Z+H)),('L',(PANEL/2,0,Z+H))],1,'Ø50 法兰，4 孔分布圆 37')
# Washer contacting inner bearing race only
washer=ring(11.9,8.35,1)
save('P05_inner_washer','608 内圈隔片',washer,[('L',(-ARM+21,0,Z+H)),('R',(ARM-21,0,Z+H)),('R',(ARM,0,Z+H)),('L',(-ARM,0,Z+H))],3,'优先使用同尺寸金属垫片')
# Twin panel on pitch frame. Coordinates X,Z. Front face Y=-35.
mid=31.; ra=[-104,-5]; rm=[59,111]
def panel(left):
    lo,hi=(-PANEL/2,mid) if left else (mid,PANEL/2)
    s=box((lo+hi)/2,0,0,hi-lo,186,7)
    s=s.edges('|Z and '+('<X' if left else '>X')).fillet(9)
    s=cut(s,[( (-1 if left else 1)*(PANEL/2-14.5),z) for z in (-33,0,33)],4.5)
    holes=[(mid+( -1 if left else 1)*x,z) for x in (11,30) for z in (-61,61)]
    s=cut(cut(s,holes,4.5),holes,8.5,2.7,6)
    if left:
        s=cut(s,[(x,z) for x in ra for z in (-84,84)],4.5,m=4,ang=90)
        s=cut(s,[(-51,0)],34,m=34,ang=90)
        s=cut(s,[(x,z) for x in (-97,-6) for z in (-47,47)],15,m=35)
        s=cut(s,[(x,z) for x in (-126,-79,-23,14) for z in (-19,19)],4.5,m=13,ang=90)
    else:
        s=cut(s,[(x,z) for x in rm for z in (-49,49)],4.5,m=9,ang=90)
        s=cut(s,[(84,-22)],24,m=63,ang=90)
        s=cut(s,[(x,z) for x in (44,124) for z in (-17,17)],4.5)
        s=cut(s,[(x,z) for x in (44,124) for z in (-17,17)],8.5,2.7,6)
        s=cut(s,[(106,z) for z in (-79,79)],9,m=42)
    return s
for left in (True,False):
    save('A01_AET' if left else 'A02_Maple','AET 天线背板' if left else '枫叶天线背板',panel(left),[('B',(0,-28,Z+H))],1,'沉孔面朝天线')
splice=cut(box(0,0,0,76,16,7,3),[(x,0) for x in (-30,-11,11,30)],4.5)
save('A03_splice','背板接缝连接条',splice,[('B',(mid,-21,Z+H+z)) for z in (-61,61)],0)
def clip(t):
    # Local XY matches installed Y,Z. The lip extends 5 mm beyond antenna edge.
    s=W('XY').polyline([(0,0),(0,16),(-5,16),(-5,4),(-t-4,4),(-t-4,-5),(-t,-5),(-t,0)]).close().extrude(16)
    return s.cut(W('YZ',origin=(-20,9,8)).circle(2.25).extrude(25))
for name,desc,xx,t,z in [('A04_AET_clip','AET 包边爪',ra,5.6,75),('A05_Maple_clip','枫叶包边爪',rm,10.6,40)]:
    save(name,desc,clip(t),[(a,(x-8,-35,Z+H+z*k)) for x in xx for k,a in [(1,'R'),(-1,'low')]],2,'接触面贴薄软垫')
# Jumper on rear of 2.4 GHz panel. Spacers integral with bracket.
tray=box(0,0,0,94,58,4,6)
for x in (-40,40):
    for y in (-17,17):tray=tray.union(cyl(x,y,4,11,18))
tray=cut(tray,list(product((-40,40),(-17,17))),4.5)
tray=cut(tray,list(product((-29,29),(-14,14))),4.2,m=9,ang=90)
tray=cut(tray,[(0,0)],19,m=17,ang=90)
save('A06_Nano_tray','Jumper Nano 架空绑带座',tray,[('B',(84,-6,Z+H))],3,'两条绑带穿 4.2×13.2 槽，可加防滑垫')
# Reference envelopes in the assembly only, never included in STL.
def hw(s,name,idx=4):add(s,'REF_'+name,idx)
hw(box(CY,0,-83,57,57,102,4),'Y57',5)
hw(cyl(CY,0,19,8,32),'Y57_shaft')
hw(ring(30.69,8,17).translate((CY,0,35.5)),'20T_5M')
hw(orient(box(0,0,-69,42.4,42.4,69,3),'L',(-ARM+8,0,Z+M)),'Y42',5)
hw(orient(cyl(0,0,0,5,24),'L',(-ARM+8,0,Z+M)),'Y42_shaft')
hw(orient(ring(18.34,5,11),'L',(-ARM-3,0,Z+M)),'20T_3M')
for sign,ax in [(-1,'L'),(1,'R')]:
    def axpart(a,x,key,idx=4):
        hw(orient(a,ax,(sign*x,0,Z+H)),key+ax,idx)
    axpart(cyl(0,0,0,8,78 if sign<0 else 62),156,'shaft')
    axpart(ring(50,8,4.5).union(ring(24,8,13).translate((0,0,4.5))).cut(cq.Compound.makeCompound([cyl(x,y,-1,5,8).val() for x,y in jp])),160,'JCS',6)
    for k in (0,13):axpart(ring(22,8,7),ARM-20+k,'608_'+str(k))
    axpart(ring(12,8.1,5),ARM-26,'collar_in',5)
    if sign>0:axpart(ring(12,8.1,5),ARM+1,'collar_out',5)
hw(box(-51,-37.5,Z+H-75,150,5,150,1),'AET',4)
hw(box(84,-40,Z+H-40,90,10,80,2),'Maple',5)
hw(box(84,9,Z+H-24,45,30,48,3),'Jumper_placeholder',5)
# pitch-line belt back surfaces, teeth omitted
def belt(p,n,c,w,th):
    R=p*n/(2*pi);r=p*20/(2*pi);a=asin((R-r)/c)
    def path(d):
        x,y=(R+d)*sin(a),(R+d)*cos(a);u,v=(r+d)*sin(a)+c,(r+d)*cos(a)
        return W('XY').moveTo(x,y).lineTo(u,v).threePointArc((c+r+d,0),(u,-v)).lineTo(x,-y).threePointArc((-R-d,0),(x,y)).close()
    return path(th).extrude(w).cut(path(0).extrude(w+2).translate((0,0,-1)))
hw(belt(5,80,CY,15,1.15).translate((0,0,36.5)),'500_5M',5)
hw(orient(belt(3,40,CP,10,.85).rotate((0,0,0),(0,0,1),-90),'L',(-ARM-3.5,0,Z+H)),'330_3M',5)
with open(out/'BOM.csv','w',encoding='utf-8-sig',newline='') as f:
    wr=csv.writer(f);wr.writerow(['编号','名称','数量','X mm','Y mm','Z mm','单件实体体积 cm³','三角面数','说明']);wr.writerows(records)
print('Export assembly',flush=True)
assy.export(str(out/'AAT_assembly.step'))
print('Complete',flush=True)
