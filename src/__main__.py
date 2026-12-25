"""VenaSure Pi web viewer. Run through an SSH local port forward."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import time, signal, os, sys, threading, zipfile, gzip
from pathlib import Path
import cv2

with zipfile.ZipFile(sys.argv[0]) as archive:
    depth = archive.read('depth.html')
    page = archive.read('index.html.gz')
lock = threading.Lock()
session=''
def reset_camera():
    global camera,session
    with lock:
        if camera is not None:
            camera.close()
            camera=None
        session=''

camera = None
last_ev = None
size = (1280,960)
profiles = {'/detail.jpg':(size,93),'/balanced.jpg':((960,720),88),'/fast.jpg':((640,480),80)}
cv2.setNumThreads(2)

def release_desktop():
    script = str(Path.home()/'VenaSure-Pi'/'venasure.py')
    for p in Path('/proc').glob('[0-9]*'):
        try:
            if p.stat().st_uid != os.getuid():
                continue
            args = (p/'cmdline').read_bytes().rstrip(b'\0').split(b'\0')
            if len(args)>=2 and args[0].split(b'/')[-1]==b'python3' and args[1]==os.fsencode(script):
                print('Closing the VenaSure desktop viewer to release the camera.')
                os.kill(int(p.name),signal.SIGTERM)
                time.sleep(1)
        except (FileNotFoundError,PermissionError,ProcessLookupError):
            pass

def frame(profile,ev):
    target, quality = profiles[profile]
    global camera,last_ev,session
    with lock:
        try:
            if camera is None:
                from picamera2 import Picamera2
                camera = Picamera2()
                camera.configure(camera.create_preview_configuration(
                    main={'size':size,'format':'RGB888'},controls={'FrameRate':20.0},buffer_count=3))
                camera.start()
                last_ev = 0
            supported = 'ExposureValue' in camera.camera_controls
            if not session and supported and ev != last_ev:
                camera.set_controls({'ExposureValue': ev})
                last_ev = ev
            raw = camera.capture_array('main')
            if raw.shape[1::-1] != target:
                raw = cv2.resize(raw,target,interpolation=cv2.INTER_AREA)
            ok, image = cv2.imencode('.jpg',raw,[cv2.IMWRITE_JPEG_QUALITY,quality])
            if not ok:
                raise RuntimeError('JPEG encoding failed')
            return image.tobytes(), supported, session
        except Exception:
            if camera is not None:
                camera.close()
                camera = None
                session=''
            raise

class Viewer(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(self,*args): pass
    def do_POST(self):
        global session
        if self.path!='/lock' or self.headers.get('Host') not in ('127.0.0.1:8765','localhost:8765') or self.headers.get('X-Lock')!='1' or self.headers.get('Sec-Fetch-Site')=='cross-site':
            return self.send_error(403)
        try:
            with lock:
                meta=camera.capture_metadata()
                camera.set_controls(dict(AeEnable=False,AwbEnable=False,ExposureTime=meta['ExposureTime'],AnalogueGain=meta['AnalogueGain'],ColourGains=tuple(meta['ColourGains'])))
                for _ in range(8):
                    camera.capture_metadata()
                session=os.urandom(12).hex()
                data=session.encode()
        except Exception as e:
            print('Lock failed',e,flush=True)
            return self.send_error(503)
        self.send_response(200)
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.headers.get('Host') not in ('127.0.0.1:8765','localhost:8765') or self.headers.get('Sec-Fetch-Site')=='cross-site':
            return self.send_error(403)
        try:
            if self.path in ('/','/depth'):
                reset_camera()
                data=depth
                mime='text/html; charset=utf-8'
                self.send_response(200)
            elif self.path=='/viewer':
                reset_camera()
                self.send_response(200)
                self.send_header('Content-Encoding','gzip')
                data=page
                mime='text/html; charset=utf-8'
            elif self.path in profiles:
                try:
                    ev=float(self.headers.get('X-EV','0'))
                    if not -2 <= ev <= 2:
                        return self.send_error(400)
                    data,supported,token=frame(self.path,ev)
                    mime='image/jpeg'
                    self.send_response(200)
                    self.send_header('X-Session',token)
                    self.send_header('X-EV-supported',str(int(supported)))
                except Exception as e:
                    print('Camera:',e,flush=True)
                    return self.send_error(503,'Camera unavailable')
            else:
                return self.send_error(404)
            self.send_header('Content-Type',mime)
            self.send_header('Cache-Control','no-store')
            self.send_header('Cross-Origin-Resource-Policy','same-origin')
            self.send_header('X-Frame-Options','DENY')
            self.send_header('Content-Length',str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except (BrokenPipeError,ConnectionResetError):
            pass

with ThreadingHTTPServer(('127.0.0.1',8765),Viewer) as server:
    if '--take-over' in sys.argv:
        release_desktop()
    print('Open http://127.0.0.1:8765 on the laptop. Ctrl+C stops the camera server.',flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        with lock:
            if camera is not None:
                camera.close()
