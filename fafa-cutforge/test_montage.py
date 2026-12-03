#!/usr/bin/env python3
"""Test FFmpeg hors ligne, sans compte ni API. Uniquement des médias synthétiques."""
import json, pathlib, subprocess, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parent
def run(args):
    subprocess.run(args,check=True)
with tempfile.TemporaryDirectory(prefix="fafa-test-") as tmp:
    d=pathlib.Path(tmp)
    run(["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=size=180x320:rate=30","-f","lavfi","-i","sine=frequency=440:sample_rate=48000","-t","2","-c:v","libx264","-threads","2","-c:a","aac",str(d/"a.mp4")])
    run(["ffmpeg","-v","error","-f","lavfi","-i","color=c=orange:s=320x180:r=30","-t","2","-c:v","libx264","-threads","2",str(d/"b.mp4")])
    run(["ffmpeg","-v","error","-f","lavfi","-i","color=c=white:s=180x320","-frames:v","1","-threads","1",str(d/"card.png")])
    manifest=d/"m.json"
    manifest.write_text(json.dumps({"scenes":[{"file":"a.mp4","start":0.5,"duration":1},{"file":"card.png","duration":1},{"file":"b.mp4","duration":1}]}))
    for preview,w,h in [(True,360,640),(False,1080,1920)]:
        out=d/("preview.mp4" if preview else "final.mp4")
        run([sys.executable,str(ROOT/"montage_fafa.py"),str(manifest),str(out)]+(["--preview"] if preview else []))
        info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(out)]))
        v=next(s for s in info["streams"] if s["codec_type"]=="video")
        a=next(s for s in info["streams"] if s["codec_type"]=="audio")
        assert (v["width"],v["height"],v["codec_name"],v["r_frame_rate"],a["codec_name"])==(w,h,"h264","30/1","aac")
        assert abs(float(info["format"]["duration"])-3)<0.15
        print(f"OK : {w}x{h}, 30 fps, H.264/AAC, décodage valide")
print("Tous les tests du moteur FFmpeg ont réussi. Aucun média utilisateur ni API externe.")
