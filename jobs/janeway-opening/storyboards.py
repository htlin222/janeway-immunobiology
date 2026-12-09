"""Shot designs keyed to the narration in the ten pilot reels."""
from math import cos, pi, sin

from drawing import BLUE, GOLD, INK, RED, TEAL, VIOLET, ease

WHITE = "#fffaf0"
NAVY = "#172c45"
WINE = "#502f31"
BROWN = "#754437"
ROSE = "#f7d4c4"
AQUA = "#d4f4ec"
SLATE = "#355574"


def label(f, x, y, name, color=INK, size=11):
    f.text(x, y, name, size, color, True, "mt")


def red_cell(f, x, y, r):
    f.dot(x, y, r, RED, INK, 2)
    f.dot(x, y, r*.52, ROSE, INK)


def pill(f, x, y, color, r=9):
    f.round((x-r*1.6, y-r*.62, x+r*1.6, y+r*.62), color, round(r), INK)


def motile(f, x, y, r, color, t):
    pts = []
    for i in range(28):
        a = i*2*pi/28
        radius = r*(1+.095*sin(5*a+t*3)+.065*cos(3*a-t*2))
        pts.append((x+radius*cos(a), y+radius*sin(a)))
    f.polygon(pts, color)
    f.dot(x-r*.22, y+r*.10, r*.35, VIOLET, INK)
    for i in range(6):
        a = i*2.4
        f.dot(x+r*.65*cos(a), y+r*.65*sin(a), max(2,r*.07), INK)


def history(f, scene, phase, u, t):
    f.round((0, 139, 360, 495), "#eed4ab", 0)
    for x in range(-50,390,22):
        f.line([(x,143),(x+62,490)], "#e8c797", 1)
    if scene in (0, 2):
        # An original engraved-style cow silhouette anchors Jenner's observation.
        f.dot(174, 286, 118, "#f8e6bf", BROWN, 1)
        f.round((70,257,244,329), "#f6efe0", 34, WINE, 2)
        f.round((220,234,283,292), "#f6efe0", 17, WINE, 2)
        f.polygon([(232,239),(218,218),(251,232)], GOLD, WINE)
        f.polygon([(267,237),(284,218),(281,252)], GOLD, WINE)
        f.round((259,269,295,292), ROSE, 10, WINE, 2)
        f.dot(267,254,3,WINE)
        f.polygon([(100,260),(148,257),(153,284),(121,301),(94,285)], WINE, None)
        f.polygon([(182,268),(214,282),(226,315),(191,325),(169,301)], WINE, None)
        for x in (94,125,200,228):
            f.line([(x,319),(x-5,362)], WINE, 9)
        sway = 8*sin(t*2.0)
        f.line([(74,274),(54,254),(45+sway,289)], WINE, 4)
        f.dot(45+sway,289,4,WINE)
        label(f,174,421,"COWPOX",WINE,14)
        if scene == 2:
            f.text(298,372,"1796",30,WINE,True,"rt")
            marker = ("Observation", "Vaccination", "Later exposure", "Ethical risk")[phase]
            label(f,174,444,marker,WINE)
        else:
            f.microbe(310-32*ease(u),344,16,t*.35)
    elif scene == 1:
        f.line([(68,181),(68,433)], BROWN, 2)
        words = ("Survivors observed","Variolation used","Smallpox risk")
        for i, title in enumerate(words):
            y = 207 + 94*i
            f.dot(68,y,10,WINE if i <= phase else WHITE,BROWN)
            f.text(94,y-13,title,20,WINE,True)
            if i == phase:
                f.line([(94,y+17),(94+173*ease(u*1.7),y+17)],BROWN,2)
    elif scene == 3:
        y = 270
        f.line([(33,y),(315,y)],WINE,2)
        for i,(x,year,detail) in enumerate(((91,"1977","Last natural case"),(245,"1980","Eradicated"))):
            f.dot(x,y,10,WINE if phase>i else WHITE,WINE)
            f.text(x,y-69,year,38,WINE,True,"mt")
            label(f,x,y+35,detail,WINE,11)
        f.wrapped(173,384,("Vaccination and surveillance","Ali Maow Maalin · Somalia","World Health Assembly")[phase],19,252,WINE,True,True)
    else:
        f.text(31,205,"FIRST",30,WINE,True)
        f.text(31,359,"LATER",30,WINE,True)
        f.arrow((47,262),(47,336),WINE)
        f.microbe(254,232,31,t*.35)
        f.dot(253,379,57,"#efe8bb",WINE,2)
        f.antibody(253,378,25,GOLD)
        f.line([(206,389),(178-39*ease(u),389)],WINE,2)
        label(f,249,453,"RECOGNITION",WINE)


def serum(f, scene, phase, u, t):
    f.round((0,154,360,466),"#0f223a",0)
    for y in (172,442):
        f.line([(25,y),(319,y)],"#39536c",1)
    def tube(x, liquid):
        f.round((x-38,226,x+38,382),"#d9f3fa",19,WHITE,2)
        f.round((x-32,279,x+32,374),liquid,12,NAVY)
        f.round((x-42,215,x+42,241),SLATE,8,WHITE)
    if scene in (0,2):
        tube(84,GOLD)
        tube(263,TEAL)
        f.arrow((129,284),(217,284),WHITE)
        f.antibody(138+77*ease(u),287,14)
        label(f,84,408,"IMMUNE SERUM",WHITE)
        label(f,263,408,"RECIPIENT",WHITE)
    elif scene == 1:
        for i,(x,name) in enumerate(((89,"KOCH"),(252,"PASTEUR"))):
            f.dot(x,295,67,SLATE,WHITE,2)
            f.dot(x,295,56,"#e4eccc",NAVY)
            label(f,x,386,name,WHITE,15)
            if not i:
                for j in range(7):
                    pill(f,x-29+(j%3)*27,275+(j//3)*19,RED,8)
            else:
                f.antibody(x,306,30)
        f.line([(36+(151 if phase else 0),425),(143+(151 if phase else 0),425)],GOLD,3)
    elif scene == 3:
        tip = 70*ease(u)
        f.antibody(176,352-tip*.50,62,GOLD)
        f.polygon([(114,186+tip*.50),(136,199+tip*.50),(136,223+tip*.50),(114,236+tip*.50),(92,223+tip*.50),(92,199+tip*.50)],RED)
        label(f,114,169,"TOXIN",WHITE)
        label(f,176,431,"ANTIBODY",WHITE)
        if phase == 2:
            f.antibody(289,315,26,TEAL)
    elif scene == 4:
        pill(f,174,300,RED,42)
        f.antibody(173,222,30)
        for i in range(12):
            angle=i*pi/6
            r=78-30*ease(u)
            f.dot(174+r*cos(angle),300+r*sin(angle),6,BLUE,WHITE)
        label(f,174,413,"COMPLEMENT",WHITE,15)
    else:
        x=57+103*ease(u)
        motile(f,193,296,97,TEAL,t)
        f.microbe(x,271,22-9*ease(u*1.3),t*.25)
        label(f,190,425,("ENGULF","INNATE DEFENSE","INNATE + ADAPTIVE")[phase],WHITE,14)


def marrow(f, scene, phase, u, t):
    # Bone cross-section, lineage branching, and a separate embryonic origin.
    if scene == 0:
        f.round((67,162,278,478),"#f4dfb3",67,BROWN,3)
        f.round((86,180,260,460),ROSE,51,BROWN,2)
        for i in range(11):
            x=106+(i%3)*53
            y=206+(i//3)*72
            f.dot(x,y,8,"#e9a6a1")
        f.cell(174,301,68,VIOLET)
        label(f,174,389,"HEMATOPOIETIC",BROWN,13)
        label(f,174,409,"STEM CELL",BROWN,13)
    elif scene == 1:
        f.cell(171,206,39,VIOLET)
        label(f,171,253,"STEM CELL")
        for x, name, color in ((82,"LYMPHOID",BLUE),(261,"MYELOID",RED)):
            f.line([(171,278),(171,299),(x,299)],BROWN,2)
            f.arrow((x,299),(x,329),BROWN)
            f.cell(x,366,32,color)
            label(f,x,414,name)
        if phase == 2:
            f.text(171,458,"Simplified lineage map",13,BROWN,True,"mt")
    elif scene == 2:
        for i,(x,y,name,color) in enumerate(((97,239,"RED CELL",RED),(259,331,"PLATELETS",GOLD),(103,421,"LEUKOCYTE",BLUE))):
            f.dot(x,y,57,WHITE)
            if i == 0:
                red_cell(f,x,y,33)
            elif i == 1:
                for j in range(6):
                    f.dot(x+cos(j*2.4)*(13+j*4),y+sin(j*2.4)*(13+j*4),7,color,INK)
            else:
                f.cell(x,y,38,color)
            f.text(x+(-64 if i == 1 else 62),y-5,name,11,BROWN,True,"rt" if i==1 else "lt")
    elif scene == 3:
        f.cell(88,263,48,GOLD)
        label(f,88,329,"YOLK SAC")
        f.arrow((136,264),(210,305),BROWN)
        for i in range(8):
            a=i*pi/4
            f.dot(236+31*cos(a),331+23*sin(a),28,VIOLET,INK)
        f.cell(220+30*ease(u),324,16,TEAL,True,True)
        label(f,231,408,"DEVELOPING BRAIN")
    else:
        for i,(x,y,name,color) in enumerate(((172,214,"BLOOD",RED),(252,374,"TISSUE",GOLD),(94,374,"LYMPH",BLUE))):
            f.dot(x,y,43,color,BROWN,2)
            label(f,x,y-6,name)
        for a,b in (((201,251),(231,328)),((204,374),(140,374)),((114,327),(147,257))):
            f.arrow(a,b,BROWN)


def atlas(f, scene, phase, u, t):
    # Atlas rows compare visibly different cell families, not interchangeable icons.
    if scene == 0:
        f.round((24,171,322,444),"#eef3cf",11)
        f.line([(174,181),(174,423)],"#85976b",1)
        f.cell(91,271,50,BLUE)
        f.cell(250,271,50,VIOLET)
        f.antibody(119,341,18)
        f.antibody(76,350,14)
        label(f,91,190,"B CELL",INK,14)
        label(f,250,190,"T CELL",INK,14)
        label(f,91,390,"BONE MARROW")
        label(f,250,390,"THYMUS")
    elif scene == 1:
        f.cell(178,299,117,TEAL,True,True)
        label(f,177,154,"INNATE LYMPHOID CELLS",INK,14)
        f.line([(118,285),(82,430)],INK,2)
        f.round((31,427,171,466),WHITE,8,INK)
        label(f,100,439,"KILLER CELL GRANULES",INK,9)
        if phase:
            f.text(202,442,"No rearranged",10,INK,True)
            f.text(202,459,"antigen receptor",10,INK,True)
    elif scene == 2:
        for i,(name,c,n) in enumerate((("Neutrophil",GOLD,3),("Eosinophil",RED,2),("Basophil",VIOLET,2))):
            y=211+104*i
            f.round((29,y-46,316,y+46),WHITE,13)
            f.cell(87,y,36,c,False,True)
            for j in range(n):
                f.dot(87+13*(j-(n-1)/2),y+8*sin(j*2.4),11,SLATE,INK)
            f.text(143,y-13,name,19,INK,True)
    elif scene == 3:
        f.round((0,169,360,275),ROSE,0)
        f.round((0,325,360,485),"#e2f0cf",0)
        for j in range(8):
            f.round((j*48,287,j*48+42,321),RED,7,INK)
        f.cell(179,213+171*ease(u),29,BLUE,True,True)
        f.text(27,190,"BLOOD",13,INK,True)
        f.text(27,414,"TISSUE",13,INK,True)
        label(f,183,465,("Monocyte","Mast-cell precursor","Dendritic cell")[phase])
    else:
        motile(f,112,318,59,GOLD,t)
        f.cell(244,318,53,BLUE)
        f.arrow((171,313),(187,313),INK)
        label(f,114,411,"INNATE")
        label(f,244,411,"ADAPTIVE")


def habitat(f, scene, phase, u, t):
    if scene == 1:
        for i,(x,y,name,c) in enumerate(((92,230,"VIRUS",RED),(247,230,"BACTERIA / ARCHAEA",BLUE),(92,386,"FUNGUS",GOLD),(247,386,"PARASITE",VIOLET))):
            f.dot(x,y,61,"#e8efe0",INK)
            if i==0:
                f.microbe(x,y,26,t*.38)
            elif i==1:
                pill(f,x,y,c,25)
            elif i==2:
                f.dot(x,y,25,c,INK,2)
                f.dot(x+24,y-21,13,c,INK,2)
            else:
                f.line([(x-35+j*5,y+16*sin(j*.52+t*2)) for j in range(15)],c,11)
            label(f,x,y+69,name)
    elif scene in (2,3):
        f.dot(167,315,126,"#9bdcd4",INK,3)
        f.dot(157,330,54,VIOLET,INK,2)
        if scene == 2:
            for i in range(5):
                if i <= phase+2:
                    a=i*2.4
                    f.microbe(164+88*cos(a),303+76*sin(a),11+6*ease(u),t*.2)
            label(f,167,460,"INTRACELLULAR")
        else:
            pill(f,305,263,RED,19)
            for i in range(7):
                r=(i*13+70*ease(u))%126
                f.dot(302-r,275+r*.48,5,GOLD,INK)
            label(f,168,460,"EXTRACELLULAR")
    else:
        f.round((0,161,360,317),"#c9ebe4",0)
        f.round((0,316,360,373),"#b4dbbf",0)
        for i in range(8):
            x=i*48
            f.round((x,358,x+45,474),GOLD,16,INK,2)
            f.dot(x+24,432,10,VIOLET,INK)
        for i in range(13):
            x=15+(i*59)%314
            y=229+(i*23)%75+8*sin(t*1.1+i)
            pill(f,x,y,(TEAL,BLUE,RED)[i%3],7)
        f.text(25,183,"LUMEN",14,INK,True)
        f.text(25,331,"MUCUS",13,INK,True)
        f.text(25,478,"EPITHELIUM",12,INK,True)
        if not scene and phase:
            f.microbe(267,260+138*ease(u),16,t*.28)


def layers(f, scene, phase, u, t):
    if scene == 0:
        # Exposure, pathogen burden and damage each receive their own miniature.
        terms=(("AVOIDANCE","Limit exposure",BLUE),("RESISTANCE","Reduce pathogen burden",GOLD),("DISEASE TOLERANCE","Limit tissue damage",TEAL))
        for i,(name,desc,c) in enumerate(terms):
            y=179+i*102
            f.round((24,y,318,y+84),c,11,INK,1)
            f.text(39,y+17,name,15,INK,True)
            f.text(39,y+43,desc,12,INK)
            if i == 0:
                f.line([(276,y+10),(276,y+72)],INK,3)
                f.microbe(263-15*ease(u),y+39,8,t*.2)
            elif i == 1:
                for j in range(4):
                    if j < 4-round(3*ease(u)):
                        f.dot(253+12*j,y+40,4,RED,INK)
            else:
                f.round((262,y+23,298,y+57),WHITE,5,INK)
                f.line([(269,y+40),(277,y+48),(291,y+32)],INK,2)
    elif scene == 2:
        f.round((19,172,325,468),"#dfe8f1",15)
        f.text(35,190,("Plasma and tissue fluid","Antibody-independent routes","An antibody-linked route")[phase],13,INK,True)
        pill(f,173,357,RED,42)
        for i in range(10):
            a=i*pi/5
            r=115-42*ease(u)
            f.dot(173+r*cos(a),357+r*.69*sin(a),6,BLUE,INK)
        if phase == 2:
            f.antibody(173,280,29)
        label(f,174,430,"COMPLEMENT ASSEMBLES")
    else:
        rows=(("SURFACE",BLUE),("MUCUS",TEAL),("EPITHELIAL CELLS",GOLD),("TISSUE",ROSE))
        for i,(name,c) in enumerate(rows):
            y=168+i*77
            f.round((0,y,360,y+76),c,0)
            f.text(25,y+(5 if i==2 else 14),name,11,INK,True)
        for i in range(8):
            f.round((i*47,344,i*47+43,385),"#f4bb60",8,INK)
        if scene == 1:
            for i in range(6):
                pill(f,49+i*47,224+8*sin(t*1.7+i),RED,8)
            for i in range(5):
                f.dot(68+i*48,293,4+2*sin(t*2+i),INK)
        else:
            f.cell(228,434,34,BLUE)
            f.microbe(217,246+166*ease(u),16,t*.25)
            f.cell(100,444,27,TEAL,True,True)


def alarm(f, scene, phase, u, t):
    if scene == 4:
        # Curves denote conceptual timing rather than measured data.
        colors=(RED,BLUE,TEAL)
        names=("Innate","Adaptive","Memory")
        f.text(25,166,"SCHEMATIC TIMING",10,WHITE,True)
        f.line([(53,203),(53,422),(307,422)],WHITE,2)
        for i in range(3):
            pts=[]
            stop=4+int(62*ease((t+i*.07)/3.1))
            for j in range(stop):
                x=j/65
                if i==0:
                    level=x/.12 if x<.12 else max(0,1-(x-.12)/.42)
                elif i==1:
                    level=max(0,1-abs(x-.52)/.32)
                else:
                    level=ease((x-.5)/.27)*.52
                pts.append((55+j*3.7,419-level*151))
            f.line(pts,colors[i],3)
            f.text(59+85*i,462,names[i],11,colors[i],True)
        label(f,92,433,"HOURS",WHITE,9)
        label(f,180,433,"DAYS",WHITE,9)
        label(f,272,433,"LATER",WHITE,9)
        return
    nodes = [(44,191),(99,266),(150,345),(205,422)]
    for i,(x,y) in enumerate(nodes):
        if i:
            px,py=nodes[i-1]
            f.arrow((px+11,py+16),(x-13,y-17),"#aeccd8")
        color=(RED,GOLD,BLUE,TEAL)[i]
        f.dot(x,y,16,color if i <= scene else "#283f57",color,2)
        label(f,x,y-7,str(i+1),NAVY if i<=scene else WHITE,12)
        f.wrapped(x+27,y-8,("Signal","Sensor","Mediator","Target")[i],14,101,WHITE,True)
    x,y=nodes[scene]
    f.dot(x,y,21+4*sin(t*3),None,WHITE)
    # The relay stays on screen while an inset demonstrates the active step.
    f.round((195,170,322,317),"#283f57",15)
    if scene == 0:
        f.microbe(225,233,16,t*.18)
        f.cell(286,233,19,VIOLET)
        f.line([(279,217),(290,226),(280,239),(292,249)],WHITE,2)
        label(f,225,276,"MICROBE",WHITE,9)
        label(f,286,276,"DAMAGE",WHITE,9)
    elif scene == 1:
        f.round((206,255,311,276),BLUE,7)
        for cx in (225,257,290):
            f.line([(cx-7,226),(cx,238),(cx+7,226)],WHITE,3)
            f.line([(cx,238),(cx,260)],WHITE,3)
        f.dot(257,193+30*ease(u),7,GOLD,INK)
        label(f,258,291,"RECEPTOR",WHITE,9)
    elif scene == 2:
        motile(f,263,235,33,TEAL,t)
        if phase == 0:
            f.microbe(214+46*ease(u),226,9,t*.24)
            label(f,258,286,"ENGULFMENT",WHITE,9)
        else:
            for i in range(4):
                f.dot(293+18*ease(u),208+16*i,3,BLUE)
            label(f,258,286,"CYTOKINE RELEASE",WHITE,9)
    elif phase == 0:
        for i in range(4):
            f.round((208+25*i,229,231+25*i,272),GOLD,7,INK)
            f.dot(220+25*i,253,4,VIOLET,INK)
            f.dot(220+25*i,222-12*ease(u),3,TEAL)
        label(f,258,291,"EPITHELIUM",WHITE,9)
    else:
        f.cell(255,234,29,BLUE,True,True)
        for i in range(6):
            a=i*pi/3
            r=32+19*ease(u)
            f.dot(255+r*cos(a),234+r*sin(a),4,GOLD)
        label(f,258,291,"INNATE LYMPHOID CELL",WHITE,9)
    details = (
        ("Damage or microbes","LPS • extracellular ATP"),
        ("Inherited receptors","Classes of signals","Direct or relayed"),
        ("Engulfment","Cytokine release"),
        ("Epithelial defenses","Innate lymphoid amplification"),
    )
    text=details[scene][min(phase,len(details[scene])-1)]
    f.wrapped(25,468,text,12,282,(RED,GOLD,BLUE,TEAL)[scene],True)


def responders(f, scene, phase, u, t):
    if scene == 0:
        f.round((0,154,360,474),"#e6ecd2",0)
        for i in range(11):
            f.line([(0,170+29*i),(360,204+25*i)],"#d0dcb8",2)
        motile(f,195,305,116,TEAL,t)
        f.microbe(52+139*ease(u),272,21-10*ease(u),t*.23)
        label(f,192,448,"TISSUE MACROPHAGE",INK,14)
    elif scene == 1:
        f.round((0,159,360,474),"#f1cfbe",0)
        for i in range(8):
            red_cell(f,32+(i*57)%308,209+i*29,15)
        f.cell(175,314,106,GOLD,False,True)
        for i,(x,y) in enumerate(((131,302),(169,329),(207,295))):
            f.dot(x,y,29,VIOLET,INK,2)
        if phase == 1:
            f.microbe(258-80*ease(u),361,16,t*.27)
        label(f,170,451,"NEUTROPHIL",INK,14)
    elif scene == 2:
        name=("EOSINOPHIL / BASOPHIL","MAST CELL PRECURSOR","MEDIATOR RELEASE")[phase]
        f.round((0,171,360,475),"#eee1f3",0)
        f.cell(106,320,87,VIOLET,True,True)
        for i in range(17):
            x=180+i*6+25*ease(u)
            y=302+72*sin(i*2.4)
            f.dot(x,y,4+(i%3),GOLD,INK)
        label(f,176,452,name,INK,13)
    else:
        f.round((0,166,360,469),"#e0e7f4",0)
        for i in range(9):
            a=i*2*pi/9
            f.line([(104,294),(104+(68+12*sin(t*2+i))*cos(a),294+78*sin(a))],INK,8)
            f.line([(104,294),(104+66*cos(a),294+75*sin(a))],GOLD,5)
        f.cell(104,294,50,GOLD)
        f.cell(270-40*ease(u),314,49,BLUE)
        f.dot(181,306,8,RED,INK)
        label(f,103,434,"DENDRITIC CELL")
        label(f,242,434,"NAIVE T CELL")


def receptors(f, scene, phase, u, t):
    # Membrane geography is fixed while the narrative spotlights different sites.
    f.round((0,158,360,475),"#e3f0f8",0)
    if scene == 0:
        for i,(x,name,c) in enumerate(((98,"ANTIGEN",RED),(250,"ADJUVANT",GOLD))):
            f.dot(x,287,65,WHITE,SLATE,2)
            if i:
                f.polygon([(x,246),(x+33,307),(x-33,307)],c)
            else:
                f.dot(x,285,32,c,INK,2)
            label(f,x,374,name)
        if phase:
            f.arrow((252,390),(252,430),SLATE)
            label(f,252,439,"INNATE SENSOR")
    elif scene == 1:
        marks=((RED,"LPS"),(BLUE,"CELL WALL"),(GOLD,"GLUCAN"),(VIOLET,"DNA MOTIFS"))
        for i,(c,name) in enumerate(marks):
            y=195+68*i
            f.round((37,y,301,y+53),WHITE,10)
            if i%2:
                pill(f,81,y+26,c,15)
            else:
                f.polygon([(80,y+9),(99,y+42),(62,y+42)],c)
            f.text(124,y+17,name,15,INK,True)
    else:
        y=245
        f.round((0,y,360,474),"#b8daef",64,SLATE,2)
        f.dot(124,357,60,"#d5efeb",SLATE,2)
        f.dot(124,357,44,WHITE,SLATE,2)
        label(f,125,430,"ENDOSOME")
        label(f,269,430,"CYTOSOL")
        label(f,170,203,"CELL SURFACE")
        x,y=(174,245) if scene==2 and phase!=0 else (124,356) if scene==2 else (261,348)
        name=(("Surface and endosomes","TLR1 / TLR2","TLR4")[phase] if scene==2 else ("NOD-like receptors","Nucleic acid sensors","Damage signals")[phase])
        f.dot(x,y,28+4*sin(t*2),None,SLATE,2)
        f.polygon([(x-11,y-9),(x+11,y-9),(x,y+11)],GOLD,INK)
        if scene==2 and not phase:
            f.dot(174,245,22+4*sin(t*2),None,SLATE,2)
        label(f,170,462,name,INK,11)


def recruit(f, scene, phase, u, t):
    # Keep a diagonal vessel boundary visible while the tissue changes state.
    if scene == 3:
        f.round((0,163,360,474),"#bde5dc",0)
        f.polygon([(17,210),(36,182),(279,386),(252,414)],BLUE,INK)
        f.dot(263,392,62,GOLD,INK,2)
        f.dot(263,392,33,TEAL,INK,2)
        for i in range(5):
            p=(u+i*.16)%1
            f.dot(36+193*p,202+164*p,6,BLUE,INK)
        label(f,81,274,"LYMPH FLOW")
        label(f,222,471,"DRAINING LYMPH NODE")
        return
    f.round((0,157,360,474),"#d4eee1",0)
    width=88+28*ease(u) if scene==1 else 88
    y=lambda x: 420-x*.62
    f.polygon([(0,y(0)),(360,y(360)),(360,y(360)+width),(0,y(0)+width)],ROSE,None)
    for i in range(12):
        x=13+i*31
        yy=y(x)
        f.line([(x-12,yy+8),(x+12,yy-8)],RED,10)
    for i in range(7):
        x=(i*47+t*23)%354
        red_cell(f,x,y(x)+48,10)
    if scene == 0:
        motile(f,104,237,54,GOLD,t)
        f.microbe(58,181,14,t*.4)
        for i in range(8):
            q=ease((u+i*.035)%1)
            f.dot(122+i*9,238+(38+i*5)*q,4,BLUE,INK)
        label(f,228,175,("CYTOKINES","RECEPTOR MATCH","CHEMOKINE GRADIENT")[phase])
    elif scene==1:
        for i in range(10):
            x=95+(i*31)%217
            f.dot(x,y(x)-7-51*((u+i*.08)%1),4,BLUE,INK)
        label(f,139,178,"FLUID + PLASMA PROTEINS")
        f.arrow((165,294),(138,219),INK)
        label(f,259,414,"BLOOD FLOW")
    else:
        x=234-72*ease(u)
        f.cell(x,y(x)+45-105*ease(u),25,GOLD,True,True)
        f.arrow((243,318),(176,239),INK)
        label(f,106,199,("ADHESION & CROSSING","NEUTROPHIL, THEN MONOCYTE")[phase])
        label(f,260,412,"BLOOD")

# Palette and title placement follow each episode's editorial device.
STORIES = {
    "001": (history, "#f8eccf", WINE, False),
    "002": (serum, NAVY, WHITE, True),
    "003": (marrow, "#faeeea", WINE, False),
    "004": (atlas, "#eff3da", "#2b402f", False),
    "005": (habitat, "#e9f3ec", "#244432", False),
    "006": (layers, "#f6edd8", "#26384b", False),
    "007": (alarm, "#172c45", WHITE, True),
    "008": (responders, "#f3e9ed", "#432c48", False),
    "009": (receptors, "#ecf4fb", "#15394d", False),
    "010": (recruit, "#e9f4ee", "#253d3a", False),
}
