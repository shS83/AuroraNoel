"""Camera poses in cylindrical coordinates about the tree."""
import math as m
from typing import NamedTuple

OUTER = 13.5
RETURN_SECONDS = 2.4
SENSITIVITY = .0022

def clamp(x, lo, hi):
    return min(hi, max(lo, x))

def inner(y):
    # Follow the cone, leaving extra room for the wooden sign at ankle height.
    return max(.95, 2.85 - .37 * y, 2.52 if y < 1.0 else 0.)

class Pose(NamedTuple):
    orbit: float
    radius: float
    height: float
    yaw: float
    pitch: float
    close: float
    title: float

    def vectors(self):
        a, r, y, yaw, pitch, _, _ = self
        cp = m.cos(pitch)
        return ((r*m.sin(a), y, r*m.cos(a)),
                (-cp*m.sin(yaw), m.sin(pitch), -cp*m.cos(yaw)))

def automatic(t, aspect, angle=None):
    a = t*m.tau/90 if angle is None else angle
    phase = t % 45
    u = clamp(min((phase-4)/15, (38-phase)/15), 0., 1.)
    close = .5-.5*m.cos(m.pi*u)
    r = min(OUTER, (11.62-6.12*close)*max(1., .84/aspect))
    y = 3.05+.23*m.sin(.21*t)
    target = 3.42-close*(.62+.52*m.cos(t*m.tau/90))
    return Pose(a, r, y, a, m.atan2(target-y, r), close, 1.)

class Camera:
    def __init__(self, aspect):
        self.aspect = aspect
        self.pose = automatic(0, aspect)
        self.manual = False
        self.offset = 0.
        self.start = None

    def toggle(self, t):
        self.manual = not self.manual
        self.start = None
        if not self.manual:
            self.offset = self.pose.orbit - t*m.tau/90
            self.start = self.pose
            self.elapsed = 0.

    def look(self, dx, dy):
        if self.manual:
            p = self.pose
            self.pose = p._replace(yaw=p.yaw-dx*SENSITIVITY,
                                   pitch=clamp(p.pitch-dy*SENSITIVITY, -1.49, 1.49))

    def advance(self, t, dt, forward=0, right=0, lift=0, speed=2.6):
        if self.manual:
            p = self.pose
            x, y, z = p.vectors()[0]
            step = speed*dt/max(1., m.sqrt(forward**2+right**2+lift**2))
            sn, cs = m.sin(p.yaw), m.cos(p.yaw)
            x += (right*cs-forward*sn)*step
            z -= (forward*cs+right*sn)*step
            y = clamp(y+lift*step, .38, 7.3)
            r = clamp(m.hypot(x,z), inner(y), OUTER)
            self.pose = Pose(m.atan2(x,z),r,y,p.yaw,p.pitch,
                             clamp((11.62-r)/6.12,0.,1.),max(0.,p.title-3*dt))
        else:
            a = t*m.tau/90+self.offset
            end = automatic(t,self.aspect,a)
            if self.start is None:
                self.pose = end
            else:
                self.elapsed += dt
                k = min(1.,self.elapsed/RETURN_SECONDS)
                k = k*k*(3.-2.*k)
                # Take the short turn even after several full mouse rotations.
                begin = self.start._replace(yaw=a+m.remainder(self.start.yaw-a,m.tau))
                self.pose = Pose(*(b+(e-b)*k for b,e in zip(begin,end)))
                if k>=1.: self.start = None
        return self.pose
