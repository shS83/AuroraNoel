"""Offline 60 fps export. Render each frame once, independent of GPU speed."""
from pathlib import Path
import argparse,sys,subprocess as sp,time,math,shutil,json
from main import gl,Noel,ASSETS
def run():
    arg=argparse.ArgumentParser()
    arg.add_argument('--cpu',action='store_true',help='Use libx264 instead of NVENC')
    arg.add_argument('--frames',type=int,help='Short technical test, does not overwrite the full-length movie')
    arg.add_argument('--hd',action='store_true',help='1920 x 1080 instead of UHD')
    opt=arg.parse_args()
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):arg.error('Install ffmpeg and ffprobe')
    music=ASSETS/'carol.mp3'
    # Count decoded samples instead of including MP3 padding in the runtime.
    decoded=sp.check_output(['ffmpeg','-v','error','-i',str(music),'-ac','1','-ar','48000','-f','s16le','-'])
    samples=len(decoded)//2
    frames=math.ceil(samples/800)
    if opt.frames is not None:
        if not 0<opt.frames<=frames:arg.error('invalid --frames')
        frames=opt.frames
    duration=min(samples/48000,frames/60)
    size=(1920,1080) if opt.hd else (3840,2160)
    name='Aurora-Noel-'+('1080p60' if opt.hd else '4K60')+('-test' if opt.frames else '')
    out=Path(name+'.mp4')
    tmp=Path(name+'.partial.mp4')
    if out.exists() or tmp.exists():arg.error('Move the existing output or partial file first: '+name)
    rate=9 if opt.hd else 32
    ctx=gl.create_standalone_context(require=330,**({'backend':'egl'} if sys.platform.startswith('linux') else {}))
    print(ctx.info['GL_RENDERER'],size,frames,'frames',duration,'s',flush=True)
    dst=ctx.simple_framebuffer(size)
    scene=Noel(ctx,size)
    encoder=['-c:v','libx264','-preset','fast'] if opt.cpu else ['-c:v','h264_nvenc','-preset','p5','-rc','vbr']
    fade=min(2.,duration/4)
    filters=f'vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,fade=t=out:st={duration-fade}:d={fade}'
    args=['ffmpeg','-hide_banner','-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{size[0]}x{size[1]}','-r','60','-i','pipe:0','-i',str(music),'-map','0:v:0','-map','1:a:0','-vf',filters,*encoder,'-b:v',f'{rate}M','-maxrate',f'{rate*3//2}M','-bufsize',f'{rate*2}M','-g','120','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-t',str(duration),'-movflags','+faststart',str(tmp)]
    start=time.monotonic()
    with sp.Popen(args,stdin=sp.PIPE) as pipe:
        try:
            for i in range(frames):
                scene.draw(i/60,dst)
                pipe.stdin.write(dst.read(components=3,alignment=1))
                if i%120==0 or i==frames-1:
                    eta=(time.monotonic()-start)*(frames-i-1)/(i+1)
                    print(f'{i+1}/{frames}  ETA {eta/60:.1f} min',flush=True)
        except BrokenPipeError:
            raise SystemExit('FFmpeg failed. Check encoder support or retry with --cpu after moving the partial file.')
    if pipe.returncode:raise SystemExit('FFmpeg failed')
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(tmp)]))
    video,audio=meta['streams'][:2]
    if (int(video['nb_frames'])!=frames or video['avg_frame_rate']!='60/1' or
        (video['width'],video['height'])!=size or audio['codec_name']!='aac' or abs(float(audio['duration'])-duration)>.06):
        raise SystemExit('Unexpected output. Check '+str(tmp))
    tmp.rename(out)
    print(out.resolve(),out.stat().st_size,'bytes')
if __name__=='__main__':run()
