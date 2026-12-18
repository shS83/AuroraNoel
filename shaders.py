HEADER = """#version 330
uniform float t;
uniform mat4 vp;
uniform vec3 eye;
uniform vec2 res;
"""
QUAD = HEADER + """
out vec2 uv;
void main(){
    vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    uv=p;gl_Position=vec4(p*2.-1.,0,1);
}
"""
SKY=HEADER+"""
in vec2 uv;out vec4 outColor;
float hash(vec2 p){return fract(sin(dot(mod(p,4096.),vec2(12.9898,78.233)))*43758.545);}
void main(){
    vec4 farPt=inverse(vp)*vec4(uv*2.-1.,1,1);
    vec3 ray=normalize(farPt.xyz/farPt.w-eye);
    float h=max(0.,ray.y), a=atan(ray.x,ray.z);
    vec3 col=mix(vec3(.027,.062,.135),vec3(.0015,.003,.018),1.-exp(-h*9.));
    float arc=h-.21-.06*sin(a*4.+t*.047)-.035*sin(8.*a-t*.06);
    float ribbon=exp(-abs(arc)*mix(48.,11.,step(0.,arc)));
    col+=mix(vec3(.03,.24,.20),vec3(.10,.055,.23),.5+.5*cos(a*7.))*.51*ribbon*
        (.67+.25*sin(47.*a+h*2.)+.08*sin(147.*a));
    vec2 cell=ray.xz/(ray.y+.25)*85.;
    float star=hash(floor(cell));
    if(star>.982 && ray.y>0.)col+=(1.-smoothstep(0.,.22,length(fract(cell)-.5)))*
        (.23+.19*sin(754.*star+t))*smoothstep(.05,.35,h);
    outColor=vec4(col,1);
}
"""
VERT=HEADER+"""
in vec3 pos,norm,color;in vec2 tex;in float mat;
out vec3 p,n,c;out vec2 uv;flat out int k;
void main(){
    p=pos;k=int(mat);uv=tex;n=norm;c=color;
    if(k==5){float a=atan(eye.x,eye.z);mat2 turn=mat2(cos(a),-sin(a),sin(a),cos(a));p.xz=turn*p.xz;n.xz=turn*n.xz;}
    if(k==8){
        vec3 right=normalize(vec3(eye.z,0,-eye.x));
        p=normalize(eye.xzz*vec3(1,0,1))*2.16+right*pos.x+vec3(0,pos.y,0);
    }
    gl_Position=vp*vec4(p,1);
}
"""
FRAG=HEADER+"""
in vec3 p,n,c;in vec2 uv;flat in int k;
out vec4 outColor;
uniform sampler2D wood,scene,shadows;
uniform samplerCube env;
float hash(vec2 q){return fract(sin(dot(q,vec2(41.123,19.783)))*43587.41);}
void main(){
    vec3 N=normalize(n),V=normalize(eye-p);
    float d=length(p-eye);
    vec3 col=c;
    if(k==0){
        float r=length(p.xz);
        float sun=exp(-.47*r*r);
        float shadow=smoothstep(.35,2.4,r);
        col=mix(vec3(.009,.015,.038),vec3(.036,.068,.142),shadow)+sun*vec3(.49,.185,.049);
        col+=.006*sin(p.z*2.+sin(p.x*1.2))+.007*hash(floor(p.xz*180.));
        col*=1.-.52*smoothstep(13.,19.,r);
        float under=texture(shadows,p.xz/64.+.5).r;
        col+=vec3(.008,.015,.027)*sin(.83*p.z+.53*p.x+1.6*sin(.64*p.x))*smoothstep(2.,11.,r);
        col+=step(.997,hash(floor(p.xz*110.)))*.64;
        col=mix(col,vec3(.021,.048,.105),smoothstep(10.,35.,d));
        col*=mix(.42,1.,under);
    }else if(k>=3 && k<=6){
        vec3 R=reflect(-V,N);
        float fres=pow(1.-abs(dot(N,V)),3.);
        vec3 refl=texture(env,R).rgb;
        float light=max(0.,dot(N,normalize(vec3(-.6,.8,.42))));
        float band=smoothstep(.87,.99,cos(R.x*10.))*smoothstep(.0,.4,R.y);
        col=c*(.105+.32*light+refl*1.3)+fres*vec3(.52,.67,.85)+
            (c+.4)*band*.5+pow(max(0.,dot(R,normalize(vec3(-.5,.7,.5)))),55.)*4.;
        if(k==4){
            vec2 q=gl_FragCoord.xy/res;
            vec3 glass=texture(scene,clamp(q+refract(-V,N,.69).xy*.025,.001,.999)).rgb;
            col=mix(glass*c,col,.25+.65*fres)+refl*.32;
        }
        if(k==5)col+=c*(.46+.42*abs(N.y));
        if(k==6)col+=c*.14;
    }else if(k==8){
        col=texture(wood,uv).rgb*vec3(1.33,1.08,.82);
    }
    outColor=vec4(col,1);
}
"""
PART=HEADER+"""
in vec3 pos,tint;in float size,phase;
out vec2 uv;out vec3 c;out float blur;
uniform int snow;
void main(){
    vec2 corner=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.;
    vec3 p=pos;
    float r=size;
    c=tint*(.85+.15*sin(t*1.65+phase));
    if(snow==1){
        p.y=mod(pos.y-t*(.42+.3*fract(phase)),13.)-.3;
        p.x+=.45*sin(.67*t+phase)+.28*p.y;
        p.z+=.24*sin(t*.5+phase*37.);
        float d=length(eye-p);
        blur=1.-smoothstep(.25,4.,d);
        r*=1.+blur*3.;
        c*=.75*smoothstep(.25,1.3,d)*(1.-.7*blur);
    }else blur=0.;
    uv=corner;
    gl_Position=vp*vec4(p,1);
    gl_Position.xy+=corner*r*vec2(res.y/res.x,1.)*2.52;
}
"""
DOT=HEADER+"""
in vec2 uv;in vec3 c;in float blur;out vec4 outColor;
uniform int snow;
void main(){
    float r=length(uv);if(r>1.)discard;
    if(snow==1){
        float f=1.-smoothstep(.53-.53*blur,1.,r);
        outColor=vec4(c*f,1);
    }else{
        float g=exp(-r*5.)+.12*exp(-r*2.)+6.*exp(-r*r*240.);
        g+=.36*exp(-min(abs(uv.x),abs(uv.y))*65.-r*4.);
        outColor=vec4(c*g*(1.-r)*.83,1);
    }
}
"""
BLUR=HEADER+"""
uniform sampler2D source;uniform vec2 stepUV;uniform int first;
in vec2 uv;out vec4 outColor;
void main(){
    vec3 sum=vec3(0);
    for(int i=-5;i<=5;i++){
        vec3 col=texture(source,uv+float(i)*stepUV).rgb;
        if(first==1)col=max(vec3(0),col-.61);
        sum+=col*(6.-abs(float(i)))/36.;
    }
    outColor=vec4(sum,1);
}
"""
FINAL=HEADER+"""
uniform sampler2D scene,bloom,letters,hud;
uniform int stats;
uniform float title;
uniform float zoom;
in vec2 uv;out vec4 outColor;
vec3 aces(vec3 x){return clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){
    vec3 col=texture(scene,uv).rgb+.69*texture(bloom,uv).rgb;
    float aspect=res.x/res.y;
    vec2 q=(uv-vec2(.5,.85+.003*sin(t*1.25)))*vec2(aspect,4.)/min(.94,aspect*.95)+.5;
    vec3 clearView=col;
    float veil=smoothstep(.70,.86,uv.y)*smoothstep(.03,.29,zoom);
    col=mix(col,min(col,vec3(.084,.134,.18))*.21+vec3(.003,.006,.02),veil);
    col*=1.-.96*dot(uv-.5,uv-.5);
    if(all(greaterThan(q,vec2(0)))&&all(lessThan(q,vec2(1)))){
        vec3 mask=texture(letters,q).rgb;
        float sweep=exp(-pow(abs(q.x+.08*q.y-1.6*fract(t/7.)+.22)*13.,2.));
        float bevel=mask.g-texture(letters,q+vec2(.001,.009)).g;
        float y=q.y+2.*pow(abs(q.x-.5),2.);
        vec3 metal=mix(vec3(.72,.255,.035),vec3(1.9,1.27,.48),.5+.47*sin(y*13.));
        col+=mask.b*vec3(.73,.3,.04);
        col=mix(col,metal*max(.18,1.+bevel*2.)+sweep*vec3(2.,2.,1.6),mask.r);
        for(int i=0;i<9;i++){
            float x=.08+.103*float(i);
            vec2 j=(q-vec2(x,.72-2.36*(x-.5)*(x-.5)))*vec2(4,1);
            col+=vec3(1.6,1.16,.52)*pow(max(0.,cos(t*2.+float(i)*4.3)),28.)*
                exp(-length(j)*23.-min(abs(j.x),abs(j.y))*165.);
        }
    }
    col=mix(clearView*(1.-.96*dot(uv-.5,uv-.5)),col,title);
    vec3 pixels=pow(aces(col*.78),vec3(.4545));
    if(stats==1){
        vec2 qh=(vec2(uv.x,1.-uv.y)*res-14.)/(vec2(420.,90.)*max(1.,res.y/1080.));
        if(all(greaterThanEqual(qh,vec2(0)))&&all(lessThanEqual(qh,vec2(1)))){
            vec4 panel=texture(hud,vec2(qh.x,1.-qh.y));
            pixels=mix(pixels,panel.rgb,panel.a);
        }
    }
    outColor=vec4(pixels,1.);
}
"""
ORB=HEADER+"""
in vec3 vertex,flatN,center,radii,tint;
in float material,angle;
out vec3 p,n,c;out vec2 uv;flat out int k;
void main(){
    k=int(material);c=tint;uv=vec2(0);
    float a=angle+.08*sin(t+angle);
    mat2 rot=mat2(cos(a),sin(a),-sin(a),cos(a));
    vec3 loc=vertex*radii;loc.xz=rot*loc.xz;
    p=center+loc;
    n=(angle>3.2 && radii.y==radii.x ? vertex : flatN)/radii;
    n.xz=rot*n.xz;
    gl_Position=vp*vec4(p,1);
}
"""
FOREST_V=HEADER+"""
in vec3 localPos;in vec2 tex,shade,xz;
in float height,width,rotation,light;
out vec2 uv;out vec3 world;out float load,needles;
void main(){
    float a=rotation;
    vec2 off=mat2(cos(a),-sin(a),sin(a),cos(a))*localPos.xz*width;
    world=vec3(xz.x+off.x*height,localPos.y*height-.17,xz.y+off.y*height);
    float moon=.56+.44*dot(normalize(off+vec2(.0001)),vec2(-.8,.6));
    load=shade.x*light*(.32+.68*moon)*smoothstep(.0,.11,length(off)+localPos.y*.086);
    needles=shade.y;uv=tex;
    gl_Position=vp*vec4(world,1.);
}
"""
FOREST_F=HEADER+"""
uniform sampler2D fir;
in vec2 uv;in vec3 world;in float load,needles;out vec4 outColor;
void main(){
    if(needles>.5 && texture(fir,uv).a<.32)discard;
    float d=distance(world,eye);
    float fog=1.-exp(-.00051*d*d-.72*exp(-max(world.y,0.)*.83));
    vec3 blue=vec3(.0019,.0055,.014)+vec3(.09,.15,.28)*load;
    vec3 haze=mix(vec3(.021,.048,.105),vec3(.011,.026,.067),smoothstep(0.,6.,world.y));
    outColor=vec4(mix(blue,haze,fog),1.);
}
"""

SPRIG_V=HEADER+"""
in vec3 vertex,normal,base,axis,lamp,rgb;
in float lum,tone;
out vec3 green;
void main(){
    vec3 f=normalize(axis);
    vec3 r=normalize(cross(f,vec3(0,1,0)));
    vec3 u=cross(r,f);
    float phi=2.1*sin(dot(base,vec3(14,22,17))+dot(axis,vec3(8,4,3)));
    mat3 frame=mat3(r*cos(phi)+u*sin(phi),u*cos(phi)-r*sin(phi),f);
    vec3 v=vertex;
    v.z*=length(axis)/.4;
    v.xy*=min(1.05,.51+1.4*length(axis));
    vec3 p=base+frame*v;
    p.y+=.008*sin(1.65*t+p.x+p.z*2.)*vertex.z*2.5;
    vec3 n=frame*normal;
    vec3 light=lamp-p;
    float warm=(.47+.53*abs(dot(n,normalize(light))))/(1.+78.*dot(light,light));
    float rim=max(0.,dot(n,vec3(-.48,.78,.39)));
    float ao=smoothstep(.04,1.0,length(p.xz)/max(.18,(5.72-p.y)*.4));
    vec3 needle=mix(vec3(.016,.09,.052),vec3(.048,.21,.091),smoothstep(.2,1.25,lum));
    green=needle*lum*tone*(vec3(.36,.6,.73)*(.46+rim)+rgb*warm*5.7);
    green+=rgb*warm*warm*lum*.18;
    green*=.22+.78*ao;
    if(lum<0.)green=vec3(.042,.019,.008)*(.53+warm);
    gl_Position=vp*vec4(p,1.);
}
"""
SPRIG_F=HEADER+"""
in vec3 green;out vec4 outColor;
void main(){outColor=vec4(green,1.);}
"""

# Lens pass runs before the decorated spruce, so distant colours cannot bleed over its silhouette.
LENS=HEADER+"""
uniform sampler2D source,depthMap;
uniform float zoom;
in vec2 uv;out vec4 outColor;
void main(){
    float z=texture(depthMap,uv).r;
    float distanceZ=8.5/(100.-z*(100.-.085));
    float farBlur=smoothstep(2.1,18.,distanceZ-length(eye.xz));
    float radius=farBlur*(.005+.004*zoom)*res.y;
    vec3 c=texture(source,uv).rgb;
    if(radius>.32){
        vec2 v=vec2(1.,0.);
        for(int i=0;i<24;i++){
            v=mat2(-.73737,.67549,-.67549,-.73737)*v;
            c+=texture(source,uv+v*sqrt((float(i)+.5)/24.)*radius/res).rgb;
        }
        c/=25.;
    }
    outColor=vec4(c,1);
    gl_FragDepth=z;
}
"""
