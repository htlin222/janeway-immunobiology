"""Compose a vertical frame around the episode's drawing and narration cue."""
from drawing import Frame, INK, MUTED, ease
from storyboards import STORIES, WHITE


def fit(f, text, width, largest, max_lines):
    size = largest
    while len(f.wrap(text,size,width,True)) > max_lines:
        size -= 1
    return size


def compose(spec,scene,number,t,progress,caption,phase=0,position=0):
    draw, background, foreground, dark = STORIES[spec["id"]]
    f = Frame(background)
    muted = "#c0d9e7" if dark else MUTED
    f.text(23,44,"JANEWAY’S IMMUNOBIOLOGY",10,muted,True)
    f.text(314,44,spec["id"],10,muted,True,"rt")
    if scene is None:
        f.text(23,101,"REFERENCES",13,muted,True)
        f.wrapped(23,139,"Janeway’s Immunobiology",27,286,foreground,True)
        f.text(23,216,"Murphy, Weaver & Berg • 10th ed. • 2022",12,muted)
        f.wrapped(23,237,spec["book"],12,280,muted)
        for i,(name,_) in enumerate(spec["sources"]):
            f.wrapped(23,288+i*36,name,12,283,foreground)
        f.text(23,466,"UP NEXT",11,muted,True)
        f.wrapped(23,490,spec["next"],22,282,foreground,True)
    else:
        y = 66+7*(1-ease(t/.5))
        heading = spec["title"] if number == 0 else scene["heading"]
        size = fit(f,heading,292,32 if number==0 else 28,2)
        f.wrapped(23,y,heading,size,292,foreground,True)
        draw(f,number,phase,position,t)
        f.text(23,492,scene["cite"],10,muted,True)
        if caption:
            size = fit(f,caption,273,15,4)
            lines = f.wrap(caption,size,273,True)
            height = len(lines)*(size+5)+15
            f.round((20,598-height,322,598),INK,13)
            f.wrapped(171,606-height,caption,size,273,WHITE,True,True)
    f.line([(23,604),(316,604)],muted,1)
    f.line([(23,604),(23+293*progress,604)],foreground,2)
    return f.image
