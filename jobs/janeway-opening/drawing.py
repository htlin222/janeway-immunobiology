"""Shared drawing primitives in 360 × 640 logical pixels."""
from functools import lru_cache
from math import atan2, cos, pi, sin

from PIL import Image, ImageDraw, ImageFont

INK = "#192838"
MUTED = "#486070"
PAPER = "#f8f5e9"
BLUE = "#74c9e6"
RED = "#f48e81"
GOLD = "#ffd979"
TEAL = "#90d8be"
VIOLET = "#b4a8eb"
W, H = 720, 1280
S = 2

@lru_cache
def font(size, bold=False):
    style = "Bold" if bold else "Regular"
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if style == 'Bold' else ''}.ttf", size*S)

def scale(points):
    return tuple(round(x*S) for x in points)

def ease(value):
    p = max(0, min(1, value))
    return p*p*(3-2*p)

class Frame:
    def __init__(self, background=PAPER):
        self.image = Image.new("RGB", (W,H), background)
        self.d = ImageDraw.Draw(self.image)

    def round(self, bounds, fill, radius=12, edge=None, width=1):
        self.d.rounded_rectangle(scale(bounds), radius=radius*S, fill=fill, outline=edge, width=width*S)

    def dot(self,x,y,r,fill,edge=None,width=1):
        self.d.ellipse(scale((x-r,y-r,x+r,y+r)),fill,outline=edge,width=width*S)

    def polygon(self, pts, fill, edge=INK):
        coords = [scale(p) for p in pts]
        self.d.polygon(coords,fill)
        if edge:
            self.d.line(coords+coords[:1],edge,width=2*S,joint="curve")

    def line(self,pts,fill=INK,width=2):
        self.d.line([scale(p) for p in pts],fill,width=width*S,joint="curve")

    def arrow(self,a,b,fill=INK):
        self.line([a,b],fill,2)
        theta=atan2(b[1]-a[1],b[0]-a[0])
        pts=[b]+[(b[0]-9*cos(theta+d),b[1]-9*sin(theta+d)) for d in (-.52,.52)]
        self.polygon(pts,fill,None)

    def text(self,x,y,value,size=12,fill=INK,bold=False,anchor="lt"):
        self.d.text(scale((x,y)),value,font=font(size,bold),fill=fill,anchor=anchor)

    def wrapped(self,x,y,value,size,width,fill=INK,bold=False,center=False):
        lines=self.wrap(value,size,width,bold)
        for n,line in enumerate(lines):
            self.text(x,y+n*(size+5),line,size,fill,bold,"mt" if center else "lt")
        return len(lines)

    def wrap(self,value,size,width,bold=False):
        lines=[""]
        for word in value.split():
            candidate=(lines[-1]+" "+word).strip()
            if font(size,bold).getlength(candidate)>width*S and lines[-1]:
                lines.append(word)
            else:
                lines[-1]=candidate
        return lines

    def cell(self,x,y,r,color,nucleus=True,granules=False):
        self.dot(x+2,y+3,r,"#c3d3d2")
        self.dot(x,y,r,color,INK,2)
        if nucleus:
            self.dot(x-r*.20,y+r*.10,r*.48,VIOLET,INK)
        self.dot(x-r*.27,y-r*.39,max(2,r*.14),"#fff7d9")
        if granules:
            for i in range(8):
                theta=i*2.4
                self.dot(x+cos(theta)*r*.71,y+sin(theta)*r*.71,r*.08,INK)

    def microbe(self,x,y,r,angle=0):
        for i in range(10):
            theta=angle+i*pi/5
            a=(x+cos(theta)*r*.78,y+sin(theta)*r*.78)
            b=(x+cos(theta)*r*1.24,y+sin(theta)*r*1.24)
            self.line([a,b],INK,2)
            self.dot(*b,2.5,RED,INK)
        self.dot(x,y,r,RED,INK,2)
        for i in range(5):
            theta=angle+i*2.4
            self.dot(x+cos(theta)*r*.52,y+sin(theta)*r*.52,max(2,r*.11),"#bf5955")

    def antibody(self,x,y,s,color=GOLD):
        for fill,width in [(INK,7),(color,4)]:
            self.line([(x-s,y-s),(x,y),(x+s,y-s)],fill,width)
            self.line([(x,y),(x,y+s)],fill,width)
