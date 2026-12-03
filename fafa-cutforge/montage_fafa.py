#!/usr/bin/env python3
"""Assemble an explicit shot list, preserving source sound; no network or AI."""
import argparse, json, pathlib, subprocess, tempfile, math

def run(args):
    subprocess.run(args, check=True)

def probe(p):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('manifest',type=pathlib.Path); ap.add_argument('output',type=pathlib.Path)
    ap.add_argument('--preview',action='store_true'); a=ap.parse_args()
    if a.output.exists(): ap.error('Sortie déjà existante : choisir un autre nom.')
    if a.output.suffix.lower() != '.mp4': ap.error('Sortie .mp4 obligatoire.')
    manifest=json.loads(a.manifest.read_text(encoding='utf-8')); base=a.manifest.resolve().parent
    w,h=(360,640) if a.preview else (1080,1920)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='fafa-') as td:
        d=pathlib.Path(td); files=[]; total=0
        for i,s in enumerate(manifest['scenes']):
            p=(base/s['file']).resolve(); start=float(s.get('start',0)); duration=float(s['duration'])
            if not all(map(math.isfinite,[start,duration])) or start<0 or duration<=0: raise ValueError(f'Scène {i+1}: temps invalide')
            img=p.suffix.lower() in {'.png','.jpg','.jpeg','.webp'}
            info=probe(p); sound=not img and any(x['codec_type']=='audio' for x in info['streams']) and not s.get('mute',False)
            if not img:
                available=float(info['format']['duration'])
                if start+duration>available+0.05: raise ValueError(f'Scène {i+1}: extrait plus long que le fichier')
            out=d/f'{i:04}.mp4'; cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-threads','2','-filter_threads','2']
            cmd+=['-loop','1','-framerate','30','-i',str(p)] if img else ['-ss',str(start),'-i',str(p)]
            if not sound: cmd+=['-f','lavfi','-i','anullsrc=r=48000:cl=stereo']
            vf=f'scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,fps=30,format=yuv420p'
            cmd+=['-map','0:v:0','-map','0:a:0' if sound else '1:a:0','-vf',vf,'-af','apad','-t',str(duration),'-c:v','libx264','-preset','veryfast','-crf','20','-threads','2','-c:a','aac','-b:a','160k','-ar','48000','-ac','2',str(out)]
            run(cmd); files.append(out); total+=duration
        if not files: raise ValueError('Aucune scène')
        concat=d/'list.txt'; concat.write_text(''.join(f"file '{p.name}'\n" for p in files))
        run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-n','-f','concat','-safe','1','-i',str(concat),'-c','copy','-movflags','+faststart',str(a.output.resolve())])
    info=probe(a.output); v=next(x for x in info['streams'] if x['codec_type']=='video'); duration=float(info['format']['duration'])
    run(['ffmpeg','-v','error','-xerror','-i',str(a.output),'-f','null','-'])
    print(f'{a.output} : {v["width"]}x{v["height"]}, {duration:.2f} s, décodage OK')
    if not 65<=duration<=75: print('ATTENTION : durée hors cible 65–75 s.')
    print('Contrôle visuel, logo, ordre des gestes et qualité du son à valider avant publication.')
if __name__=='__main__': main()
