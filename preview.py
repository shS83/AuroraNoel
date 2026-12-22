"""Headless video preview using EGL and FFmpeg."""
from main import *
import subprocess
fps=20
ctx=gl.create_standalone_context(backend='egl')
size=(960,540)
dest=ctx.simple_framebuffer(size)
scene=Noel(ctx,size)
with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x540','-r',str(fps),'-i','-','-i',str(ASSETS/'carol.mp3'),'-vf','vflip','-af','afade=t=out:st=6:d=2','-shortest','-pix_fmt','yuv420p','-preset','veryfast','-crf','17','-c:v','libx264','-c:a','aac','-movflags','+faststart','../Aurora-Noel-0.5.mp4'],stdin=subprocess.PIPE) as video:
    for frame in range(8*fps):
        scene.draw(2.5*frame/fps,dest)
        video.stdin.write(dest.read())
