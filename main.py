"""Aurora Noel | Santeri 2026"""
import os,sys,time,math,traceback
from pathlib import Path
os.environ['PYGAME_HIDE_SUPPORT_PROMPT']='1'
import pygame as pg
import moderngl as gl
from PIL import Image
import numpy as np
import geometry as geo
import shaders as sh
from camera import automatic,Camera

ROOT=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parent))
ASSETS=ROOT/'assets'

def camera_matrix(position, direction, aspect):
    """Right-handed OpenGL projection, column-major float32 uniform."""
    eye = np.asarray(position, dtype=np.float64)
    forward = np.asarray(direction, dtype=np.float64)
    forward = forward / np.linalg.norm(forward)
    side = np.cross(forward, (0., 1., 0.))
    side /= np.linalg.norm(side)
    view = np.eye(4)
    view[:3, :3] = (side, np.cross(side, forward), -forward)
    view[:3, 3] = -view[:3, :3] @ eye
    near, far = .085, 100.
    scale = 1. / math.tan(math.radians(21.))
    projection = np.array([
        [scale/aspect, 0., 0., 0.],
        [0., scale, 0., 0.],
        [0., 0., (far+near)/(near-far), 2.*far*near/(near-far)],
        [0., 0., -1., 0.]])
    return (projection @ view).astype('f4').tobytes(order='F')

class Noel:
    def __init__(self,ctx,size,low=False):
        self.ctx=ctx
        self.size=size
        self.progs=[]
        def program(v,f):
            p=ctx.program(vertex_shader=v,fragment_shader=f)
            self.progs.append(p)
            for name,i in dict(fir=0,shadows=1,wood=2,env=3,scene=4,bloom=5,letters=6,source=7,depthMap=8,hud=9).items():
                if name in p:p[name].value=i
            if 'res' in p:p['res'].value=size
            return p
        def quad(f):return ctx.vertex_array(program(sh.QUAD,f),[])
        self.sky=quad(sh.SKY)
        self.finish=quad(sh.FINAL)
        self.blur=quad(sh.BLUR)
        self.lens=quad(sh.LENS)
        mesh,balls,lights,snow,shoots=geo.build(low)
        twig,groups=geo.needle_sprays(shoots,lights,low)
        self.sprigs=ctx.vertex_array(program(sh.SPRIG_V,sh.SPRIG_F),[
            (ctx.buffer(twig),'3f 3f 1f','vertex','normal','lum'),
            (ctx.buffer(groups),'3f 3f 1f 3f 3f /i','base','axis','tone','lamp','rgb')])
        self.nshoots=len(groups)
        self.branches=ctx.vertex_array(program(sh.VERT,sh.FRAG),[
            (ctx.buffer(mesh),'3f 3f 3f 2f 1f','pos','norm','color','tex','mat')])
        fp=program(sh.FOREST_V,sh.FOREST_F)
        self.forest=[]
        shadow=np.ones((512,512),dtype='f4')
        for vertices,trees in geo.winter_forest(low):
            for x,z,h,w,_,_ in trees:
                ix,iz=round(256+x*8),round(256+z*8)
                if abs(x)>28 or abs(z)>28:continue
                dx,dz=np.ogrid[-32:32,-32:32]
                shadow[iz-32:iz+32,ix-32:ix+32]*=1-.91*np.exp(-(dx**2+dz**2)/(h*w*2.35)**2)
            vao=ctx.vertex_array(fp,[
                (ctx.buffer(vertices),'3f 2f 2f','localPos','tex','shade'),
                (ctx.buffer(trees),'2f 1f 1f 1f 1f /i','xz','height','width','rotation','light')])
            self.forest.append((vao,len(trees)))
        self.balls=[]
        bp=program(sh.ORB,sh.FRAG)
        for i,b in enumerate(balls):
            vao=ctx.vertex_array(bp,[
                (ctx.buffer(geo.sphere(min(1,i) if low else i)),'3f 3f','vertex','flatN'),
                (ctx.buffer(b),'3f 3f 3f 1f 1f /i','center','radii','tint','material','angle')])
            self.balls.append((vao,len(b)))
        self.fx=[]
        for i,data in enumerate((lights,snow)):
            prog=program(sh.PART,sh.DOT)
            prog['snow']=i
            self.fx.append((ctx.vertex_array(prog,[(ctx.buffer(data),'3f 3f 1f 1f /i','pos','tint','size','phase')]),len(data)))
        self.images={1:ctx.texture((512,512),1,shadow.tobytes(),dtype='f4')}
        self.images[1].repeat_x=self.images[1].repeat_y=False
        for i,name in enumerate(['fir',None,'sign',None,None,None,'gold']):
            if not name:continue
            im=Image.open(ASSETS/(name+'.png')).convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            tex=ctx.texture(im.size,4,im.tobytes())
            tex.build_mipmaps()
            tex.repeat_x=tex.repeat_y=False
            self.images[i]=tex
        cube=ctx.texture_cube((256,256),3,dtype='f2')
        for f,data in enumerate(geo.environment()): cube.write(f,data)
        self.images[3]=cube
        def buffer(dim,depth):
            tex=ctx.texture(dim,4,dtype='f2')
            tex.repeat_x=tex.repeat_y=False
            return ctx.framebuffer(tex,ctx.depth_renderbuffer(dim) if depth else None)
        self.world=buffer(size,True)
        samples=0 if low else (4 if size[0]<=1920 else 2)
        self.focus=self.world
        if samples and ctx.max_samples>=samples:
            try:
                self.focus=ctx.framebuffer(ctx.renderbuffer(size,4,samples=samples,dtype='f2'),
                                           ctx.depth_renderbuffer(size,samples=samples))
            except gl.Error:
                self.focus=self.world
        depth=ctx.depth_texture(size)
        depth.compare_func=''
        depth.filter=(gl.NEAREST,gl.NEAREST)
        bg=ctx.texture(size,4,dtype='f2')
        bg.repeat_x=bg.repeat_y=False
        self.hdr=ctx.framebuffer(bg,depth)
        self.ping=[buffer(tuple(max(1,x//4) for x in size),False) for i in range(2)]
        self.passes=2 if low else 4
        self.status=ctx.texture((420,90),4)
        self.status.repeat_x=self.status.repeat_y=False
        self.stats=False
        self.low=low

    def update_hud(self,fps,cam):
        if not pg.font.get_init(): pg.font.init()
        font=pg.font.Font(None,24)
        picture=pg.Surface((420,90),pg.SRCALPHA)
        pg.draw.rect(picture,(6,12,26,214),picture.get_rect(),border_radius=10)
        lines=[f"{fps:.1f} FPS    {1000/max(1,fps):.1f} ms    {self.size[0]} x {self.size[1]}",
               f"{'Kevyt' if self.low else 'Tarkka'}    {self.nshoots*(162 if self.low else 367):,} neulasta",
               f"{'Vapaa' if cam.manual else 'Kierto'}    Etäisyys {cam.pose.radius:.1f} m    Korkeus {cam.pose.height:.1f} m"]
        for i,line in enumerate(lines):
            picture.blit(font.render(line,True,(255,225,164) if i==0 else (220,238,255)),(14,9+i*25))
        self.status.write(pg.image.tobytes(picture,'RGBA',True))

    def draw(self,t,output,angle=None,pose=None):
        ctx=self.ctx
        w,h=self.size
        pose=pose or automatic(t,w/h,angle)
        position,direction=pose.vectors()
        eye=position
        vp=camera_matrix(position,direction,w/h)
        close=pose.close
        self.status.use(9)
        self.finish.program['title'].value=pose.title
        self.finish.program['stats'].value=int(self.stats)
        for p in self.progs:
            if 'vp' in p:p['vp'].write(vp)
            if 'eye' in p:p['eye'].value=tuple(eye)
            if 'zoom' in p:p['zoom'].value=close
            if 't' in p:p['t'].value=t
        for i,obj in self.images.items():obj.use(i)
        ctx.enable_only(0)
        self.hdr.use()
        self.hdr.clear()
        self.world.color_attachments[0].use(4)
        self.sky.render(vertices=3)
        ctx.enable_only(gl.DEPTH_TEST)
        self.branches.render(vertices=6) # ground
        for vao,count in self.forest:vao.render(instances=count)
        self.focus.use()
        self.focus.clear()
        self.hdr.color_attachments[0].use(7)
        self.hdr.depth_attachment.use(8)
        ctx.depth_func='<='
        self.lens.render(vertices=3)
        ctx.depth_func='<'
        self.hdr.color_attachments[0].use(4)
        self.branches.render(first=6,vertices=self.branches.vertices-6)
        self.sprigs.render(instances=self.nshoots)
        if self.focus is not self.world:
            ctx.copy_framebuffer(self.world,self.focus)
        ctx.copy_framebuffer(self.hdr,self.world)
        self.hdr.use()
        self.world.color_attachments[0].use(4)
        for vao,count in self.balls:vao.render(instances=count)
        ctx.enable(gl.BLEND)
        ctx.blend_func=gl.ONE,gl.ONE
        self.hdr.depth_mask=False
        for vao,count in self.fx:vao.render(vertices=3,instances=count)
        self.hdr.depth_mask=True
        ctx.enable_only(0)
        src=self.hdr
        for i in range(self.passes):
            dst=self.ping[i%2]
            dst.use()
            src.color_attachments[0].use(7)
            self.blur.program['stepUV'].value=(1/dst.width,0) if i%2==0 else (0,1/dst.height)
            self.blur.program['first'].value=int(i==0)
            self.blur.render(vertices=3)
            src=dst
        output.use()
        self.hdr.color_attachments[0].use(4)
        src.color_attachments[0].use(5)
        self.finish.render(vertices=3)

def main():
    low='--low' in sys.argv
    if '--render' in sys.argv:
        ctx=gl.create_standalone_context(**({'backend':'egl'} if sys.platform.startswith('linux') else {}))
        size=(1280,720) if low else (1920,1080)
        dest=ctx.simple_framebuffer(size)
        scene=Noel(ctx,size,low)
        for s in sys.argv[sys.argv.index('--render')+1:]:
            scene.draw(float(s),dest)
            Image.frombytes('RGB',size,dest.read()).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save('noel-'+s+'.png')
        return
    pg.display.init()
    pg.display.set_caption('Aurora Noel  •  Hyvää joulua!')
    pg.display.set_icon(pg.image.load(str(ASSETS/'icon.png')))
    pg.display.gl_set_attribute(pg.GL_CONTEXT_MAJOR_VERSION,3)
    pg.display.gl_set_attribute(pg.GL_CONTEXT_MINOR_VERSION,3)
    pg.display.gl_set_attribute(pg.GL_CONTEXT_PROFILE_MASK,pg.GL_CONTEXT_PROFILE_CORE)
    full='--window' not in sys.argv
    native=pg.display.get_desktop_sizes()[0]
    window=tuple(int(x*.8) for x in native)
    def open_display():
        screen=pg.display.set_mode(native if full else window,pg.OPENGL|pg.DOUBLEBUF|(pg.FULLSCREEN if full else 0))
        pg.mouse.set_visible(not full)
        ctx=gl.create_context()
        out=ctx.detect_framebuffer()
        size=screen.get_size()
        scale=min(1.,1280/size[0]) if low else 1.
        return Noel(ctx,tuple(round(x*scale) for x in size),low),out
    scene,out=open_display()
    music=False
    try:
        pg.mixer.init()
        pg.mixer.music.load(str(ASSETS/'carol.mp3'))
        pg.mixer.music.set_volume(.52)
        music='--mute' not in sys.argv
        if music:pg.mixer.music.play(-1)
    except (pg.error,OSError):pass
    clock=pg.time.Clock()
    t=0.;pause=False
    cam=Camera(native[0]/native[1])
    captured=False
    warp=False
    hud=False
    refresh=0.
    def capture(on):
        nonlocal captured,warp
        captured=on
        pg.event.set_grab(on)
        warp=False
        try:
            pg.mouse.set_relative_mode(on)
        except pg.error:
            warp=on
            if on:pg.mouse.set_pos(pg.display.get_surface().get_rect().center)
        pg.mouse.set_visible(not on and (not full or cam.manual))
        pg.mouse.get_rel()
    while True:
        dt=min(clock.tick(60)/1000,.16)
        for e in pg.event.get():
            if e.type==pg.QUIT:return
            if e.type==pg.WINDOWFOCUSLOST and captured:
                capture(False)
            if e.type==pg.MOUSEBUTTONDOWN and e.button==1 and cam.manual and not captured:
                capture(True)
            if e.type==pg.MOUSEMOTION and captured and not warp:
                cam.look(*e.rel)
            if e.type!=pg.KEYDOWN or getattr(e,'repeat',False):continue
            if e.key==pg.K_ESCAPE:
                if not cam.manual:return
                cam.toggle(t)
                capture(False)
            if e.key==pg.K_c:
                cam.toggle(t)
                capture(cam.manual)
            if e.key==pg.K_F3:
                hud=not hud
                refresh=0.
            if e.key==pg.K_SPACE:pause=not pause
            if e.key==pg.K_m and pg.mixer.get_init():
                music=not music
                if music:pg.mixer.music.play(-1)
                else:pg.mixer.music.stop()
            if e.key in (pg.K_F11,pg.K_l):
                if e.key==pg.K_l:low=not low
                else:full=not full
                capture(False)
                scene.ctx.release()
                del scene,out
                pg.display.quit()
                pg.display.init()
                pg.display.set_caption('Aurora Noel')
                scene,out=open_display()
                capture(cam.manual)
                refresh=0.
        if not pause:t+=dt
        if captured:
            if warp:
                cx,cy=pg.display.get_surface().get_rect().center
                x,y=pg.mouse.get_pos()
                if pg.mouse.get_focused():
                    cam.look(x-cx,y-cy)
                    pg.mouse.set_pos((cx,cy))
            k=pg.key.get_pressed()
            speed=.78 if k[pg.K_LCTRL] else 5.2 if k[pg.K_LSHIFT] else 2.6
            cam.advance(t,dt,k[pg.K_w]-k[pg.K_s],k[pg.K_d]-k[pg.K_a],k[pg.K_e]-k[pg.K_q],speed)
        elif not cam.manual:
            cam.advance(t,dt)
        scene.stats=hud
        refresh-=dt
        if hud and refresh<=0.:
            scene.update_hud(clock.get_fps(),cam)
            refresh=.2
        scene.draw(t,out,pose=cam.pose)
        pg.display.flip()

if __name__=='__main__':
    try:main()
    except Exception:
        if sys.platform=='win32':
            import ctypes
            ctypes.windll.user32.MessageBoxW(0,traceback.format_exc(),'Aurora Noel',16)
        raise
    finally:pg.quit()
