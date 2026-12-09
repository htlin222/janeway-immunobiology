"""Deterministic cartoon motion drawn at 720 × 1280 on Actions."""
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
    def __init__(self):
        self.image = Image.new("RGB", (W,H), PAPER)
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

def art(f,name,t,p):
    beat=ease(t/.85)
    bob=sin(t*2.4)*3
    label=lambda x,y,value: f.text(x,y,value,12,INK,True,"mt")
    if name == "shield":
        f.dot(171,291,87,"#dcefe6")
        f.microbe(76+52*ease(t/2.2),274+bob,17,t*.22)
        f.polygon([(170,213),(232,239),(228,304),(207,340),(170,365),(132,340),(113,304),(108,239)],TEAL)
        f.line([(147,284),(165,303),(201,260)],"#255d55",8)
        label(171,397,"ADAPTIVE IMMUNITY")
    elif name == "history":
        f.line([(58,289),(289,289)],MUTED,2)
        for i,(x,date,title) in enumerate([(75,"CENTURIES","Observation"),(171,"PRE-1796","Variolation"),(273,"1796","Vaccination")]):
            f.dot(x,289,14,(BLUE,GOLD,TEAL)[i],INK,2)
            label(x,245,date)
            label(x,320,title)
        f.microbe(169,381+bob,16,t*.5)
        label(171,423,"VARIOLATION CARRIED RISK")
    elif name == "cow":
        f.dot(172,282,84,"#f9e6bd")
        f.round((93,244,133,278),RED,15,INK,2)
        f.round((211,244,251,278),RED,15,INK,2)
        f.polygon([(119,261),(110,223),(147,244),(196,244),(231,222),(225,265)],GOLD)
        f.round((121,243,222,328),"#fff7df",34,INK,2)
        f.round((139,294,205,327),RED,14,INK,2)
        for x in (150,194):
            f.dot(x,277,4,INK)
            f.dot(x,311,3,INK)
        f.microbe(260,345+bob,17,t*.22)
        label(171,393,"COWPOX  •  1796")
    elif name == "calendar":
        for i,(x,year,line) in enumerate([(108,"1977","Last natural case"),(233,"1980","Eradicated")]):
            f.round((x-53,232,x+53,342),"#fff7db",14,INK,2)
            f.round((x-53,232,x+53,255),(RED,TEAL)[i],10,INK,2)
            f.text(x,278,year,27,INK,True,"mt")
            label(x,368,line)
        f.arrow((164,284),(175,284))
    elif name == "transfer":
        for x,color in ((99,BLUE),(241,TEAL)):
            f.round((x-32,242,x+32,353),"#f6fcfc",14,INK,2)
            f.round((x-27,283,x+27,347),color,10)
            f.round((x-34,235,x+34,255),INK,6)
        f.arrow((137,293),(201,293))
        f.antibody(142+50*ease(t/2.5),282+bob,12)
        label(99,383,"IMMUNE SERUM")
        label(241,383,"RECIPIENT")
    elif name == "culture":
        for x,color in ((105,BLUE),(237,TEAL)):
            f.dot(x,291,54,color,INK,2)
            f.dot(x,291,46,"#edf6e7",INK)
        for i in range(5):
            f.microbe(84+i*10,276+sin(i*2)*18,5,t*.4)
        f.antibody(237,285+bob,21)
        label(105,369,"MICROBES")
        label(237,369,"VACCINATION")
    elif name == "bind":
        y=326-61*ease(t/2.1)
        f.polygon([(171,234),(188,244),(188,262),(171,272),(154,262),(154,244)],RED)
        f.antibody(186,y+17,17)
        label(171,210,"TOXIN")
        label(171,378,"ANTIBODY")
    elif name == "complement":
        f.microbe(171,299,43,t*.09)
        f.antibody(171,230+bob,16)
        for i in range(8):
            theta=i*pi/4
            r=78-18*ease(t/2.1)
            f.dot(171+cos(theta)*r,299+sin(theta)*r,7,BLUE,INK)
        label(171,396,"COMPLEMENT PROTEINS")
    elif name == "engulf":
        f.cell(177,296,70,TEAL,True,True)
        x=64+113*ease(t/3.3)
        f.microbe(x,287+bob,15-7*ease((t-3)/1.0),t*.5)
        label(171,401,"PHAGOCYTOSIS")
    elif name == "marrow":
        f.round((60,224,282,371),"#f7d6c7",48,INK,2)
        for i in range(9):
            x=81+(i%3)*81
            y=248+(i//3)*48
            f.dot(x,y,8,"#eaadab")
        f.cell(171,295+bob,48,VIOLET)
        label(171,405,"HEMATOPOIETIC STEM CELL")
    elif name == "branch":
        f.cell(171,239+bob,38,VIOLET)
        label(171,293,"BLOOD STEM CELL")
        for x,color,caption in [(96,BLUE,"LYMPHOID"),(246,RED,"MYELOID")]:
            f.arrow((171,318),(171+(x-171)*beat,318+34*beat),MUTED)
            f.cell(x,385,25,color)
            label(x,425,caption)
    elif name == "animals":
        f.cell(76,289+bob,33,RED,False)
        f.dot(76,289+bob,17,"#f7b2a5",INK)
        for i in range(4):
            f.dot(170+cos(i*2.4)*20,290+sin(i*2.4)*23+bob,7,GOLD,INK)
        f.cell(265,289+bob,34,BLUE,True,True)
        for x,caption in ((76,"RED CELL"),(170,"PLATELETS"),(265,"WHITE CELL")):
            label(x,365,caption)
    elif name == "embryo":
        f.cell(77,296,32,GOLD)
        f.arrow((116,296),(178,296))
        for x,y in [(221,265),(253,267),(209,292),(240,304),(266,295),(224,326),(255,322)]:
            f.dot(x,y,21,VIOLET,INK)
        f.cell(236,296,15,TEAL,True,True)
        label(77,369,"YOLK SAC")
        label(240,369,"DEVELOPING BRAIN")
    elif name == "loop":
        points=[(171,226),(256,346),(85,346)]
        for i,((x,y),caption,color) in enumerate(zip(points,("BLOOD","TISSUE","LYMPH"),(RED,GOLD,BLUE))):
            ax,ay=points[(i+1)%3]
            f.arrow((x+.27*(ax-x),y+.27*(ay-y)),(ax+.27*(x-ax),ay+.27*(y-ay)))
            f.dot(x,y,36,color,INK,2)
            label(x,y-5,caption)
        travel=p*3
        x,y=points[int(travel)%3]
        ax,ay=points[(int(travel)+1)%3]
        q=travel%1
        f.dot(x+(ax-x)*q,y+(ay-y)*q,4,TEAL,INK)
    elif name in ("lymphoid","innate","granulocytes"):
        groups = {
            "lymphoid": [(79,BLUE,"B CELL"),(171,VIOLET,"T CELL"),(263,TEAL,"PLASMA CELL")],
            "innate": [(108,TEAL,"NK CELL"),(235,BLUE,"OTHER ILCs")],
            "granulocytes": [(76,GOLD,"NEUTROPHIL"),(172,RED,"EOSINOPHIL"),(269,VIOLET,"BASOPHIL")],
        }
        for i,(x,color,caption) in enumerate(groups[name]):
            y=290+sin(t*2.5+i)*4+15*(1-ease(t-.19*i))
            f.cell(x,y,32,color,name!="granulocytes",name!="lymphoid")
            if name == "granulocytes":
                lobes = (3,2,2)[i]
                for j in range(lobes):
                    f.dot(x+(j-(lobes-1)/2)*12,y+sin(j*2)*7,10,"#8068aa",INK)
            if caption == "PLASMA CELL":
                for side in (-1,1):
                    f.antibody(x+side*39,y+sin(t*2)*8,6)
            label(x,363,caption)
    elif name == "migration":
        f.round((46,222,297,277),"#f4cbc5",12,INK)
        f.round((46,326,297,406),"#cce8df",12,INK)
        f.arrow((171,276),(171,329),MUTED)
        f.cell(171,246+111*ease(t/2.8),22,BLUE,True,True)
        f.text(60,240,"BLOOD",11,INK,True)
        f.text(60,350,"TISSUE",11,INK,True)
    elif name == "barrier":
        f.round((43,280,298,317),"#cde8dc",12)
        for i in range(7):
            x=47+i*36
            f.round((x,318,x+34,365),GOLD,8,INK)
            f.dot(x+17,349,5,VIOLET,INK)
        for i in range(6):
            x=58+i*44
            y=256+sin(t*2+i)*9
            f.round((x-9,y-4,x+9,y+4),[BLUE,RED,TEAL][i%3],4,INK)
        label(171,213,"MICROBES")
        label(171,293,"MUCUS")
        label(171,390,"EPITHELIUM")
    elif name == "classes":
        f.microbe(101,247+bob,20,t*.27)
        f.round((208,231+bob,264,263+bob),BLUE,16,INK,2)
        f.dot(104,358,23,GOLD,INK,2)
        f.dot(121,337+bob,11,GOLD,INK,2)
        pts=[(198+j*5,355+sin(t*2+j*.42)*13) for j in range(16)]
        f.line(pts,INK,8)
        f.line(pts,VIOLET,5)
        for x,y,title in [(101,284,"VIRUSES"),(237,284,"BACTERIA / ARCHAEA"),(101,396,"FUNGI"),(237,396,"PARASITES")]:
            label(x,y,title)
    elif name in ("intracellular","outside"):
        f.cell(171,297,74,BLUE)
        x=68+115*ease(t/2.4) if name=="intracellular" else 261+bob
        f.microbe(x,272,18,t*.3)
        if name == "outside":
            for i in range(4):
                f.dot(242-9*i,281+i*7,4,RED,INK)
        label(171,399,"INSIDE A HOST CELL" if name=="intracellular" else "OUTSIDE HOST CELLS")
    elif name == "defense":
        for i,(title,color) in enumerate([("AVOIDANCE",BLUE),("RESISTANCE",GOLD),("DISEASE TOLERANCE",TEAL)]):
            y=221+i*67
            x=53+15*(1-ease(t-.34*i))
            f.round((x,y,294,y+46),color,10,INK)
            label(173,y+16,title)
    elif name == "signals":
        f.cell(72,295,31,TEAL)
        f.cell(268,295,33,BLUE)
        f.arrow((112,295),(229,295),MUTED)
        for i in range(4):
            x=120+((t*31+i*22)%103)
            f.dot(x,278+sin(t*3+i)*7,5,GOLD,INK)
        label(72,361,"SOURCE")
        label(171,244,"SIGNAL")
        label(268,361,"RESPONDER")
    elif name == "recognition":
        f.round((49,311,291,360),BLUE,16,INK,2)
        for x in (91,171,251):
            f.line([(x-10,287),(x,302),(x+10,287)],INK,5)
            f.line([(x,302),(x,321)],INK,4)
        y=233+50*ease(t/2.2)
        f.polygon([(160,y-7),(182,y-7),(171,y+9)],GOLD)
        label(171,394,"INNATE RECOGNITION RECEPTORS")
    elif name == "tempo":
        f.line([(67,280),(279,280)],MUTED,2)
        for i,(x,title,scale_text,color) in enumerate([
            (75,"INNATE","Hours",GOLD),(171,"ADAPTIVE","Days",BLUE),(268,"MEMORY","Longer",TEAL)
        ]):
            f.dot(x,280,16+5*ease(t-.45*i),color,INK,2)
            label(x,323,title)
            f.text(x,343,scale_text,13,MUTED,False,"mt")
        f.dot(69+206*ease(t/4.2),250,5,RED,INK)
    elif name == "release":
        f.cell(113,298,51,VIOLET,True,True)
        for i in range(7):
            x=146+min(125,18*i+34*ease(t-.13*i))
            y=295+sin(i*2)*35
            f.dot(x,y,6,GOLD,INK)
        label(171,400,"MEDIATOR RELEASE")
    elif name == "dendritic":
        cx,cy=121,286+bob
        for i in range(8):
            angle=i*pi/4
            f.line([(cx,cy),(cx+52*cos(angle),cy+52*sin(angle))],INK,7)
            f.line([(cx,cy),(cx+48*cos(angle),cy+48*sin(angle))],GOLD,4)
        f.cell(cx,cy,32,GOLD)
        f.cell(259-30*ease(t/3),291,34,BLUE)
        f.dot(165,291,6,RED,INK)
        label(116,392,"DENDRITIC CELL")
        label(243,392,"T CELL")
    elif name == "compartments":
        f.round((63,219,278,400),BLUE,48,INK,2)
        f.dot(131,301,36,"#e2f0eb",INK,2)
        f.dot(131,301,20,"#b8dfd3",INK)
        for x,y in [(175,225),(139,294),(218,331)]:
            f.dot(x,y,7+1.5*sin(t*3+x),GOLD,INK)
        f.text(195,239,"SURFACE",10,INK,True)
        f.text(103,348,"ENDOSOME",10,INK,True)
        f.text(194,355,"CYTOSOL",10,INK,True)
    elif name == "vessel":
        height=32+12*ease(t/3)
        f.round((44,274-height,298,274+height),"#f5c6c2",19,INK,2)
        for i in range(5):
            x=58+((t*33+i*44)%218)
            f.cell(x,274+sin(i)*14,11,RED,False)
        for i in range(5):
            x=81+42*i
            y=324+((t*21+13*i)%52)
            f.dot(x,y,4,BLUE,INK)
        label(171,395,"FLUID INTO TISSUE")
    else:
        raise ValueError(f"Unknown visual {name}")

def compose(spec,scene,number,t,progress,caption):
    f=Frame()
    for x in range(11,351,13):
        for y in range(9,637,13):
            f.dot(x,y,.48,"#dae1d4")
    f.text(23,54,"IMMUNOBIOLOGY",12,MUTED,True)
    f.text(306,54,f"CH. 01 / {spec['id']}",11,MUTED,True,"rt")
    f.line([(23,75),(306,75)],INK,1)
    if scene is None:
        f.text(23,114,"REFERENCES",15,MUTED,True)
        f.wrapped(23,150,"Janeway’s Immunobiology",25,282,bold=True)
        f.text(23,216,"Murphy, Weaver & Berg • 10th ed. • 2022",12,MUTED)
        f.wrapped(23,234,spec["book"],12,280,MUTED)
        for i,(name,_) in enumerate(spec["sources"]):
            f.wrapped(23,284+i*36,name,12,283)
        f.text(23,474,"UP NEXT",11,MUTED,True)
        f.wrapped(23,496,spec["next"],21,282,bold=True)
    else:
        size=27
        while len(f.wrap(scene["heading"],size,285,True))>2:
            size-=1
        f.wrapped(23,97,scene["heading"],size,285,bold=True)
        f.round((22,180,319,452),"#edf1e5",21,INK)
        art(f,scene["visual"],t,progress)
        f.text(25,466,scene["cite"],10,MUTED,True)
        if caption:
            f.round((22,491,319,583),INK,13)
            size=15
            while len(f.wrap(caption,size,269,True))>4:
                size-=1
            f.wrapped(171,501,caption,size,269,"white",True,True)
    f.round((23,588,317,592),"#ced8ce",2)
    f.round((23,588,23+294*progress,592),"#408678",2)
    return f.image
