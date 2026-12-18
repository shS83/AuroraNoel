import numpy as np
from math import sin,cos,pi,sqrt
import random,itertools
V=lambda *p: np.array(p,dtype=float)
up=V(0,1,0)
def radial(a): return V(sin(a),0,cos(a))
def unit(v): return v/np.linalg.norm(v)

def sphere(detail):
    f=(1+sqrt(5))/2
    pts=[np.roll(unit(V(0,a,b*f)),i) for i in range(3) for a in [-1,1] for b in [-1,1]]
    triangles=[(a,b,c) for a,b,c in itertools.combinations(pts,3)
               if min(a@b,b@c,c@a)>.44]
    for _ in range(detail):
        old,triangles=triangles,[]
        for a,b,c in old:
            x,y,z=unit(a+b),unit(b+c),unit(c+a)
            triangles.extend([(a,x,z),(b,x,y),(c,y,z),(x,y,z)])
    return np.array([[*v,*unit(a+b+c)] for a,b,c in triangles for v in (a,b,c)],'f4')

def build(low):
    rng=random.Random(2412)
    u=rng.uniform
    shoots=[]; mesh=[]; lights=[]; balls=[[],[],[]]
    def face(pts,k,col):
        a,b,c=pts[:3]
        n=unit(np.cross(b-a,c-a))
        for i in ((0,1,2,0,2,3) if len(pts)==4 else (0,1,2)):
            mesh.append((*pts[i],*n,*col,*[(0,0),(1,0),(1,1),(0,1)][i],k))
    def card(p,w,h,k,c): face((p-w,p+w,p+w+h,p-w+h),k,c)
    def rod(p,q,w,c,k=7):
        a=unit(q-p)
        b=np.cross(a,up if abs(a[1])<.95 else V(1,0,0))
        b=unit(b)*w
        card(p,b,q-p,k,c)
        card(p,np.cross(b,a),q-p,k,c)
    def lamp(p,size,col): lights.append((*p,*col,size,u(0,50)))
    def ball(p,r,c,kind,detail=1,stretch=1):
        balls[detail].append((*p,r,r*stretch,r,*c,kind,u(0,6.28)))
    gold=V(1,.54,.11)
    warm=V(1,.46,.115)
    card(V(0,0,-80),V(80,0,0),V(0,0,160),0,gold)
    rod(V(0,0,0),up*5.57,.13,V(.088,.037,.016))
    # Keep the original seeded ornament arrangement independent of the forest.
    for _ in range(237*3):rng.random()
    # Layered boughs, with side shoots and upright new growth
    for level in range(22):
        y=.99+level*.212
        count=round(23-level*.65)
        for i in range(count):
            a=2*pi*i/count+level*1.73+u(-.08,.08)
            R=radial(a);T=radial(a+pi/2)
            L=(.09+1.79*(1-level/22)**1.11)*u(.86,1.08)
            h=u(.19,.32)
            def branch(t):
                return R*(L*t)+up*(y-L*(h*t+.07*sin(t*pi)))
            rod(branch(0),branch(.94),.026,V(.047,.031,.009))
            for j in range(3 if low else 5):
                t=.23+j*(.67/(2 if low else 4))
                p=branch(t)
                for s in (-1,1):
                    end=branch(min(1.05,t+.26))+T*s*(.35-.13*t)*min(1,L)+up*u(-.1,.16)
                    axis=end-p
                    w=unit(np.cross(axis,up))
                    c=V(.74,.91,.85)*u(.43,1.05)*(.58+.48*t)
                    rng.random() # retain seeded layout
                    shoots.append((*p,*axis,c[1]))
                    if (not low and j==2) or (low and j==1):
                        shoots.append((*p,*(axis+up*.092),c[1]*.92))
            shoots.append((*branch(.65),*(branch(1.12)-branch(.65)+up*.14),.88))
    for i in range(10):
        shoots.append((0,5.15,0,*(up*.55+radial(i+1.57)*.135),.94))
    # Swags of golden beads and bulbs
    for i in range(810):
        t=i/810; a=t*14*pi
        y=.61+t*4.74+.087*cos(a*6)
        r=.16+(5.48-y)*.382
        p=up*y+radial(a)*r
        ball(p,.021,gold,6,0)
        if i%4==0:
            c=rng.choice([warm,warm,warm,V(1,.78,.39),V(.97,.058,.019),V(.03,.6,.35)])
            lamp(p+radial(a)*.045,u(.19,.32),c)
    for i in range(300):
        y=u(.6,5.46); a=u(0,6.28)
        lamp(up*y+radial(a)*(.1+(5.48-y)*u(.25,.39)),u(.12,.25),warm)
    palette=[V(.95,.018,.032),gold,V(.98,.12,.038),V(.98,.8,.55),V(.055,.25,.83),V(.72,.87,1)]
    for j in range(12):
        count=round(22-1.55*j)
        for i in range(count):
            a=2*pi*(i+u(-.2,.2))/count+j*2.4
            y=.69+j*.39+u(-.116,.116)
            p=up*y+radial(a)*(.108+(5.47-y)*u(.355,.394))
            r=u(.083,.155)*(1-.052*y)
            k=rng.choice([3,3,3,4,4])
            c=rng.choice(palette) if k==3 else V(.83,.97,1)
            spike=rng.random()<.17
            if spike:r*=.46;k=4;c=V(.82,.94,1)
            stretch=3.45 if spike else 1
            ball(p,r,c,k,0 if spike else rng.choice([1,1,2,2]),stretch)
            cap=p+up*r*stretch
            ball(cap,.029,gold,6,0)
            rod(cap,cap+.124*up,.004,gold,6)
    # Double-sided folded five-point star
    mid=up*5.91
    for j in range(10):
        def tip(i):
            a=i*pi/5
            return mid+V(sin(a),cos(a),0)*(.415 if i%2==0 else .19)
        for s in [-1,1]:
            face([tip(j),tip(j+1),mid+V(0,0,.148*s)],5,gold*(1 if j%2 else .65))
        if j%2==0:lamp(tip(j),.1,warm*.1)
    lamp(mid,.95,warm*1.5)
    card(V(0,.104,0),V(.665,0,0),up*.575,8,gold)
    snow=[]
    for i in range(2900 if low else 7300):
        snow.append((u(-16,16),u(0,13),u(-16,16),.69,.84,1,u(.006,.026),u(0,100)))
    return np.array(mesh,'f4'),[np.array(b,'f4') for b in balls],np.array(lights,'f4'),np.array(snow,'f4'),np.array(shoots,'f4')

def environment(side=256):
    # Radiance cube for glass and metallic surfaces
    rng=np.random.default_rng(59)
    u,v=np.meshgrid(*([np.linspace(-1,1,side)]*2))
    w=np.ones_like(u)
    for xyz in [(w,-v,-u),(-w,-v,u),(u,w,v),(u,-w,-v),(u,-v,w),(-u,-v,-w)]:
        x,y,z=np.array(xyz)/np.sqrt(1+u*u+v*v)
        a=np.arctan2(x,z)
        val=np.where(y<-.13,.68,.07+.22*np.maximum(0,y))
        sky=val[:,:,None]*[.66,.82,1.]
        sky[(y>-.13)&(y<.12+.05*np.sin(a*50))]*=.1
        for i in range(115):
            dist=(u-rng.uniform(-1,1))**2+(v-rng.uniform(-1,1))**2
            sky+=np.exp(-dist[:,:,None]/rng.uniform(.00012,.002))*[7,4,1.4]
        yield sky.astype('f2')

def winter_forest(low):
    """Four families of snow-laden spruce, instanced in irregular rings."""
    rng=random.Random(9217)
    u=rng.uniform
    groups=[[] for _ in range(6)]
    for radius,count in [(19,27),(25,49),(34,66),(45,78)]:
        for i in range(count):
            if low and radius==45: continue
            a=(i+u(-.35,.35))*2*pi/count
            r=radius+u(-1.6,2.1)
            h=u(3.4,8.5)*(1 if radius<30 else 1.24)
            groups[rng.randrange(4) if radius<30 else 4+rng.randrange(2)].append((r*sin(a),r*cos(a),h,u(.72,1.23),u(0,6.28),u(.55,1.05)))
    for family,instances in enumerate(groups):
        distant=family>=4
        verts=[]
        def quad(a,b,c,d,light,twig=0):
            for point,x,y in [(a,0,0),(b,1,0),(c,1,1),(a,0,0),(c,1,1),(d,0,1)]:
                verts.append((*point,x,y,light,twig))
        for i in range(6):
            a=radial(i*pi/3);b=radial((i+1)*pi/3)
            quad(a*.016,b*.016,up*.99+b*.002,up*.99+a*.002,0.)
        tiers=9 if distant else (12 if low else 17)
        for j in range(tiers):
            t=j/tiers
            y=.163+.814*t
            total=round((7 if low or distant else 11)-t*4)
            for i in range(total):
                angle=(i+u(-.32,.32))*2*pi/total+2.4*j
                axis=radial(angle);side=radial(angle+pi/2)
                length=(.014+.182*(1-t)**.86)*u(.68,1.16)
                base=up*(y+u(-.023,.023))
                fall=u(.24,.57)-t*.41
                def limb(p,v,L,width):
                    # Pendulous branch with much darker hanging needles underneath.
                    tip=p+(v-up*fall)*L
                    w=side*width
                    quad(p-w*.94,p+w*.94,tip+w*.75-up*.023,tip-w*.75-up*.023,.04,1.)
                    quad(p-up*.028,p+up*.012,tip+up*.014,tip-up*.047,.02,1.)
                    # Thin snowy sprays on the upper side instead of solid snow masses.
                    for x in (-1,1):
                        sideTip=tip+w*x*.44+up*u(-.016,.015)
                        h=w*.84+up*.023*x
                        quad(p-h,p+h,sideTip+h*.65,sideTip-h*.65,u(.19,.82),1.)
                limb(base,axis,length,.045*(1-.64*t))
                if not low and not distant and j<tiers-2:
                    for s in (-1,1):
                        limb(base+(axis-up*(fall+.2))*length*u(.22,.51),axis+side*s*.63,length*u(.38,.57),.024*(1-.55*t))
        yield np.array(verts,'f4'),np.array(instances,'f4')

def needle_sprays(shoots,lights,low):
    """Reusable twig mesh in local metres. Emit needles spiralling round lateral shoots."""
    rand=random.Random(236)
    u=rand.uniform
    mesh=[]
    def emit(point,normal,brightness):
        mesh.append((*point,*normal,brightness))
    def sprig(base,end,count,radius):
        axis=unit(end-base)
        side=unit(np.cross(axis,V(0,1,0)))
        back=np.cross(axis,side)
        # small conical woody centre
        for j in range(5):
            n=side*cos(j*2*pi/5)+back*sin(j*2*pi/5)
            n2=side*cos((j+1)*2*pi/5)+back*sin((j+1)*2*pi/5)
            for point in (base+n*radius,base+n2*radius,end):
                emit(point,n,-1.)
        for j in range(count):
            s=(j+.45)/count
            a=j*2.39996+u(-.35,.35)
            out=side*cos(a)+back*sin(a)
            normal=unit(out-axis*.24)
            b=base+(end-base)*s
            length=u(.043,.079)*(1-.30*s**4)
            tip=b+unit(out+axis*(u(.25,1.14)+2*s**6))*length
            w=np.cross(out,axis)*u(.00265,.00465)*(1.36 if low else 1.)
            lum=u(.48,1.17)
            emit(b-w,normal,lum*.52)
            emit(b+w,normal,lum*.52)
            emit(tip,normal,lum*1.35)
    sprig(V(0,0,0),V(0,0,.4),48 if low else 87,.008)
    for i in range(3 if low else 4):
        z=.045+i*(.113 if low else .08)
        for sign in (-1,1):
            sprig(V(0,0,z),V(sign*(.114-.15*z),u(-.05,.077),z+.138),19 if low else 35,.004)
    # Closest Christmas bulb per shoot. Transfer actual bulb position and colour to the GPU.
    lamps=lights[:503,:6]
    data=[]
    for group in np.array_split(shoots,32):
        centers=group[:,:3]+group[:,3:6]*.67
        idx=np.argmin(((centers[:,None]-lamps[None,:,:3])**2).sum(axis=2),axis=1)
        data.append(np.column_stack((group,lamps[idx])))
    return np.array(mesh,'f4'),np.concatenate(data).astype('f4')
