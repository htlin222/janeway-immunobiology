"""Render English Shorts and their source notes on GitHub-hosted runners."""
import io
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import wave

from PIL import Image
import numpy as np
from piper_tts import PiperVoice, SynthesisConfig

from visuals import compose

FPS = 30

def srt_time(seconds):
    ms = round(seconds * 1000)
    sec, ms = divmod(ms, 1000)
    minute, sec = divmod(sec, 60)
    hour, minute = divmod(minute, 60)
    return f"{hour:02}:{minute:02}:{sec:02},{ms:03}"

def synthesize(spec, voice, path):
    sample_rate = voice.config.sample_rate
    chunks = []
    cues = []
    scenes = []
    samples = int(.20*sample_rate)
    chunks.append(np.zeros(samples, dtype=np.float32))
    settings = SynthesisConfig(length_scale=1.01, volume=.76)
    for index, scene in enumerate(spec["scenes"]):
        scene_start = 0 if index == 0 else samples/sample_rate
        for phase, sentence in enumerate(scene["lines"]):
            audio = io.BytesIO()
            with wave.open(audio, "wb") as wav:
                voice.synthesize_wav(sentence, wav, syn_config=settings)
            audio.seek(0)
            with wave.open(audio, "rb") as wav:
                assert wav.getframerate() == sample_rate
                assert wav.getnchannels() == 1 and wav.getsampwidth() == 2
                pcm = np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2")
            start = samples/sample_rate
            samples += len(pcm)
            cues.append((start, samples/sample_rate, sentence, phase))
            chunks.append(pcm.astype(np.float32)/32768)
            pause = int(.18*sample_rate)
            chunks.append(np.zeros(pause, dtype=np.float32))
            samples += pause
        pause = int(.34*sample_rate)
        chunks.append(np.zeros(pause, dtype=np.float32))
        samples += pause
        scenes.append((scene_start, samples/sample_rate, scene))

    credits_start = samples/sample_rate
    tail = int(7.0*sample_rate)
    chunks.append(np.zeros(tail, dtype=np.float32))
    samples += tail
    scenes.append((credits_start, samples/sample_rate, None))
    mixed = np.concatenate(chunks)
    # A quiet synthesized accent at each change of scene.
    ticks = np.arange(int(sample_rate*.48))/sample_rate
    envelope = np.minimum(ticks/.035, 1)*np.exp(-9*ticks)
    for index, (start, _, _) in enumerate(scenes):
        frequency = (392, 440, 349, 392, 523, 440, 392)[index % 7]
        accent = .052*envelope*(np.sin(2*math.pi*frequency*ticks)+.28*np.sin(4*math.pi*frequency*ticks))
        offset = round(start*sample_rate)
        mixed[offset:offset+len(accent)] += accent
    with wave.open(str(path), "wb") as wav:
        wav.setparams((1, 2, sample_rate, 0, "NONE", "not compressed"))
        wav.writeframes((np.clip(mixed,-.98,.98)*32767).astype("<i2").tobytes())
    return scenes, cues

def verify(path):
    result = subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)])
    probe = json.loads(result)
    video = next(s for s in probe["streams"] if s["codec_type"] == "video")
    audio = next(s for s in probe["streams"] if s["codec_type"] == "audio")
    assert (video["width"],video["height"],video["codec_name"],video["pix_fmt"]) == (1080,1920,"h264","yuv420p")
    assert audio["codec_name"] == "aac"
    assert 15 < float(probe["format"]["duration"]) <= 180

def render(spec, voice, out):
    stem = out/f"janeway-{spec['id']}"
    with tempfile.TemporaryDirectory() as directory:
        wav = Path(directory)/"narration.wav"
        scenes, cues = synthesize(spec,voice,wav)
        total = scenes[-1][1]
        if total > 179.9:
            raise ValueError(f"{spec['id']}: duration {total:.1f} exceeds Shorts limit")
        mp4 = stem.with_suffix(".mp4")
        command = [
            "ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24",
            "-video_size","720x1280","-framerate",str(FPS),"-i","pipe:0","-i",str(wav),
            "-vf","scale=1080:1920:flags=lanczos,format=yuv420p","-c:v","libx264",
            "-preset","veryfast","-crf","19","-threads","3","-c:a","aac","-b:a","128k",
            "-af","loudnorm=I=-16:LRA=7:TP=-1.5","-ar","48000","-movflags","+faststart",
            str(mp4),
        ]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
            scene_index = cue_index = 0
            for frame in range(math.ceil(total*FPS)):
                seconds = frame/FPS
                while seconds >= scenes[scene_index][1] and scene_index+1 < len(scenes):
                    scene_index += 1
                while cue_index+1 < len(cues) and seconds >= cues[cue_index+1][0]:
                    cue_index += 1
                start, end, scene = scenes[scene_index]
                begin, finish, phrase, phase = cues[cue_index]
                if begin < start:
                    phase = 0
                caption = phrase if begin <= seconds < finish else ""
                position = min(1,max(0,(seconds-begin)/(finish-begin))) if begin >= start else 0
                picture = compose(spec,scene,scene_index,seconds-start,seconds/total,caption,phase,position)
                encoder.stdin.write(picture.tobytes())
            encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError(f"Encoder failed for {spec['id']}")
        verify(mp4)
        frames = Image.new("RGB",(180*len(scenes), 640),"#fff")
        for i,(start,end,scene) in enumerate(scenes):
            scene_cues = [cue for cue in cues if start <= cue[0] < end]
            marks = [scene_cues[0],scene_cues[-1]] if scene_cues else [(start,end,"",0)]*2
            for row,(a,b,caption,phase) in enumerate(marks):
                mid = a+(b-a)*(.36 if row == 0 else .70)
                picture = compose(spec,scene,i,mid-start,mid/total,caption,phase,(mid-a)/(b-a))
                frames.paste(picture.resize((180,320),Image.Resampling.LANCZOS),(180*i,320*row))
            if i == 0:
                a,b,_,phase = marks[0]
                compose(spec,scene,i,a+(b-a)*.5-start,a/total,"",phase,.5).save(stem.with_suffix(".jpg"),quality=94)
        frames.save(stem.with_suffix(".qa.jpg"),quality=91)
    subtitles = "\n".join(
        f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{textwrap.fill(line, width=44)}\n"
        for i,(a,b,line,_) in enumerate(cues,1)
    )
    stem.with_suffix(".srt").write_text(subtitles,encoding="utf-8")
    pages = "–".join(map(str,spec["pdf_pages"]))
    refs = "\n".join(f"{name}\n{link}" for name,link in spec["sources"])
    stem.with_suffix(".txt").write_text(
        f"{spec['title']} | Immunobiology {spec['id']}\n\n"
        f"{spec['scenes'][0]['lines'][0]}\n\n"
        "Textbook: Murphy KM, Weaver C, Berg LJ. Janeway’s Immunobiology. "
        "10th ed. W. W. Norton; 2022. Ebook ISBN 9780393884678.\n"
        f"{spec['book']}. Source PDF pages {pages} (physical PDF page count).\n"
        f"https://digital.wwnorton.com/janeway10\n\n{refs}\n\n"
        f"Next: {spec['next']}\n\nOriginal explanatory illustrations and synthesized English narration.\n"
        "#Immunology #Immunobiology #Shorts\n",encoding="utf-8",
    )
    print(f"{spec['id']}: {total:.1f}s at {FPS} fps")

def main():
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise SystemExit("Video rendering requires GitHub Actions")
    shard, count = map(int,sys.argv[1:3])
    out = Path(sys.argv[3])
    out.mkdir(parents=True,exist_ok=True)
    specs = sorted(Path("reels").glob("*.json"))
    if not 1 <= count <= len(specs) or not 0 <= shard < count:
        raise SystemExit(f"Expected 1–{len(specs)} shards and valid shard index")
    voice = PiperVoice.load("en_US-lessac-medium.onnx")
    for file in specs[shard::count]:
        render(json.loads(file.read_text(encoding="utf-8")),voice,out)

if __name__ == "__main__":
    main()
