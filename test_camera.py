import unittest, math, random
from camera import automatic,Camera,OUTER,inner

class TestCamera(unittest.TestCase):
    def test_handoff(self):
        for t in (0,10,20,61,195):
            cam=Camera(16/9)
            cam.advance(t,.02)
            cam.toggle(t)
            assert cam.pose==automatic(t,16/9)
            cam.look(64000,200)
            cam.advance(t,.12,1,1,1)
            saved=cam.pose.vectors()
            cam.toggle(t)
            cam.advance(t,0)
            for x,y in zip(saved,cam.pose.vectors()):
                self.assertLess(math.dist(x,y),1e-10)
            cam.advance(t+3,3)
            self.assertIsNone(cam.start)
            self.assertAlmostEqual(cam.pose.yaw,cam.pose.orbit)
    def test_bounds(self):
        cam=Camera(16/9)
        cam.toggle(0)
        for i in range(250):cam.advance(0,.1,1)
        self.assertAlmostEqual(cam.pose.radius,inner(cam.pose.height))
        for i in range(250):cam.advance(0,.1,-1)
        self.assertAlmostEqual(cam.pose.radius,OUTER)
        rng=random.Random(44)
        for i in range(8000):
            cam.look(rng.randint(-80,80),rng.randint(-80,80))
            p=cam.advance(0,.16,rng.choice([-1,1]),1,rng.choice([-1,1]),5.2)
            self.assertTrue(inner(p.height)<=p.radius<=OUTER)
            self.assertTrue(.38<=p.height<=7.3)
    def test_controls(self):
        cam=Camera(16/9)
        cam.toggle(0)
        cam.advance(0,.1,1,1,1)
        x,y,z=cam.pose.vectors()[0]
        self.assertTrue(x>0 and y>3.05 and z<11.62)
        cam.look(40,-20)
        self.assertLess(cam.pose.yaw,0)
        self.assertGreater(cam.pose.pitch,0)

if __name__=='__main__':unittest.main()
