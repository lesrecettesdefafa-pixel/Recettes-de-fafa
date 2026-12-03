#!/usr/bin/env python3
"""Local/private Codespaces UI. No external API. Start only after verifying budget."""
import argparse, hmac, http.server, json, os, pathlib, re, secrets, shutil, subprocess, sys, tempfile, threading, urllib.parse
ROOT=pathlib.Path(__file__).resolve().parent
TOKEN=secrets.token_urlsafe(24)
WORK=pathlib.Path(tempfile.mkdtemp(prefix='fafa-ui-'))
LOCK=threading.Lock()
UPLOADS={}
JOBS={}
MAX_CHUNK=512*1024
MEDIA={'.mp4','.mov','.webm','.mkv','.png','.jpg','.jpeg','.webp','.m4v'}
MAX_UPLOAD=500*1024*1024
MAX_TOTAL=2*1024*1024*1024
class Handler(http.server.BaseHTTPRequestHandler):
    def respond(self,status,data,mime='text/plain; charset=utf-8'):
        if isinstance(data,str): data=data.encode()
        self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.send_header('Referrer-Policy','no-referrer');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(data)
    def js(self,obj): self.respond(200,json.dumps(obj,ensure_ascii=False),'application/json')
    def auth(self,query):
        token=self.headers.get('X-Fafa-Token','') or query.get('token',[''])[0]
        if not hmac.compare_digest(token,TOKEN): self.respond(403,'Session privée requise.');return False
        return True
    def log_message(self,format,*args): pass
    def do_GET(self):
        u=urllib.parse.urlsplit(self.path);q=urllib.parse.parse_qs(u.query)
        if u.path=='/': return self.respond(200,(ROOT/'interface.html').read_bytes(),'text/html; charset=utf-8')
        if u.path=='/inspiration': return self.respond(200,(ROOT/'inspiration.html').read_bytes(),'text/html; charset=utf-8')
        if not self.auth(q): return
        if re.fullmatch(r'/job/[a-f0-9]{32}',u.path):
            job=JOBS.get(u.path.split('/')[-1])
            return self.js(job.copy()) if job else self.respond(404,'Traitement introuvable')
        if not re.fullmatch(r'/result/[a-f0-9]{32}',u.path): return self.respond(404,'Introuvable')
        p=WORK/(u.path.split('/')[-1]+'.mp4')
        if not p.is_file(): return self.respond(404,'Export introuvable')
        size=p.stat().st_size;start,end=0,size-1;status=200
        if self.headers.get('Range'):
            m=re.fullmatch(r'bytes=(\d+)-(\d*)',self.headers['Range'])
            if not m: return self.respond(416,'Plage invalide')
            start=int(m[1]);end=min(int(m[2]),end) if m[2] else end
            if start>end: return self.respond(416,'Plage invalide')
            status=206
        self.send_response(status);self.send_header('Content-Type','video/mp4');self.send_header('Accept-Ranges','bytes');self.send_header('Content-Length',str(end-start+1));self.send_header('Cache-Control','no-store');self.send_header('Referrer-Policy','no-referrer')
        if status==206:self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
        if q.get('download')==['1']:self.send_header('Content-Disposition','attachment; filename="Fafa.mp4"')
        self.end_headers()
        with p.open('rb') as f:
            f.seek(start);remaining=end-start+1
            while remaining:
                chunk=f.read(min(1024*1024,remaining));self.wfile.write(chunk);remaining-=len(chunk)
    def do_POST(self):
        u=urllib.parse.urlsplit(self.path);q=urllib.parse.parse_qs(u.query)
        if not self.auth(q):return
        try:n=int(self.headers.get('Content-Length','0'))
        except ValueError:return self.respond(400,'Longueur invalide')
        if not LOCK.acquire(blocking=False):return self.respond(409,'Un traitement est déjà en cours.')
        try:
            if u.path=='/upload/start':
                ext=pathlib.Path(q.get('name',[''])[0]).suffix.lower()
                size=int(q.get('size',['0'])[0])
                if ext not in MEDIA or not 0<size<=MAX_UPLOAD:return self.respond(400,'Format non accepté ou fichier trop volumineux (500 Mo max).')
                used=sum(x.stat().st_size for x in WORK.iterdir() if x.is_file())
                reserved=sum(x['size']-x['offset'] for x in UPLOADS.values())
                if used+reserved+size>MAX_TOTAL:return self.respond(400,'Limite de session 2 Go atteinte.')
                ident=secrets.token_hex(16)+ext
                (WORK/(ident+'.part')).touch(exist_ok=False)
                UPLOADS[ident]={'size':size,'offset':0}
                return self.js({'file':ident,'offset':0})
            if u.path=='/upload/chunk':
                ident=q.get('file',[''])[0]
                offset=int(q.get('offset',['-1'])[0])
                upload=UPLOADS.get(ident)
                if not upload:return self.respond(404,'Envoi introuvable. Recommencer.')
                if not 0<n<=MAX_CHUNK:return self.respond(413,'Bloc trop volumineux.')
                body=self.rfile.read(n)
                if len(body)!=n:return self.respond(400,'Bloc incomplet.')
                p=WORK/(ident+'.part')
                if offset<upload['offset'] and offset+n<=upload['offset']:
                    with p.open('rb') as f:
                        f.seek(offset)
                        if f.read(n)!=body:return self.respond(409,'Bloc différent.')
                    return self.js({'offset':upload['offset']})
                if offset!=upload['offset'] or offset+n>upload['size']:return self.respond(409,'Position de bloc incorrecte.')
                with p.open('ab') as f:f.write(body)
                upload['offset']+=n
                return self.js({'offset':upload['offset']})
            if u.path=='/upload/finish':
                ident=q.get('file',[''])[0]
                upload=UPLOADS.get(ident)
                if not upload:
                    if re.fullmatch(r'[a-f0-9]{32}\.[a-z0-9]+',ident) and (WORK/ident).is_file():return self.js({'file':ident})
                    return self.respond(404,'Envoi introuvable.')
                if upload['offset']!=upload['size']:return self.respond(409,'Envoi incomplet.')
                (WORK/(ident+'.part')).rename(WORK/ident)
                del UPLOADS[ident]
                return self.js({'file':ident})
            if u.path!='/render' or not 0<n<=100000:return self.respond(400,'Requête invalide')
            data=json.loads(self.rfile.read(n));scenes=data['scenes'];preview=data.get('preview') is True
            if not isinstance(scenes,list) or not 1<=len(scenes)<=100:return self.respond(400,'1 à 100 scènes nécessaires.')
            total=0
            for s in scenes:
                name=s['file'];p=WORK/name
                if pathlib.Path(name).name!=name or not p.is_file() or p.suffix not in MEDIA:raise ValueError('Média invalide')
                total+=float(s['duration'])
            if not 0<total<=180:return self.respond(400,'Durée maximale 180 secondes.')
            if shutil.disk_usage(WORK).free<1024**3:return self.respond(400,'Espace disque insuffisant.')
            if any(j['state']=='running' for j in JOBS.values()):return self.respond(409,'Montage déjà en cours.')
            ident=secrets.token_hex(16);manifest=WORK/(ident+'.json');manifest.write_text(json.dumps({'scenes':scenes}));out=WORK/(ident+'.mp4')
            cmd=[sys.executable,str(ROOT/'montage_fafa.py'),str(manifest),str(out)]+(['--preview'] if preview else [])
            JOBS[ident]={'state':'running','id':ident}
            def render_job():
                try:
                    r=subprocess.run(cmd,capture_output=True,text=True,timeout=900)
                    if r.returncode:
                        out.unlink(missing_ok=True)
                        JOBS[ident]={'state':'error','message':(r.stderr or r.stdout)[-2000:]}
                    else:
                        JOBS[ident]={'state':'done','id':ident,'message':r.stdout.replace(str(out),'MP4 prêt')}
                except (OSError,subprocess.TimeoutExpired) as exc:
                    out.unlink(missing_ok=True)
                    JOBS[ident]={'state':'error','message':str(exc)}
                finally:manifest.unlink(missing_ok=True)
            threading.Thread(target=render_job,daemon=True).start()
            return self.js({'job':ident})
        except (ValueError,TypeError,KeyError,OSError,subprocess.TimeoutExpired) as e:return self.respond(400,str(e))
        finally:LOCK.release()
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--port',type=int,default=8000);ap.add_argument('--budget-verifie',action='store_true');a=ap.parse_args()
    if os.getenv('CODESPACES')=='true' and not a.budget_verifie:ap.error('Vérifier le blocage des dépenses avant usage.')
    server=http.server.ThreadingHTTPServer(('127.0.0.1',a.port),Handler)
    if os.getenv('CODESPACE_NAME') and os.getenv('GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN'):
        url=f'https://{os.environ["CODESPACE_NAME"]}-{a.port}.{os.environ["GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN"]}'
    else:url=f'http://127.0.0.1:{a.port}'
    print(f'Atelier privé : {url}/#{TOKEN}',flush=True)
    print('Télécharger les exports avant de fermer. Les médias temporaires sont supprimés à l’arrêt normal.',flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close();shutil.rmtree(WORK,ignore_errors=True)
