import sys,os,re,json,threading,http.server,functools,time,glob
from playwright.sync_api import sync_playwright
ROOT='/home/claude/work/site'; ML='/home/claude/work/npm/ml5/node_modules/maplibre-gl/dist/'; FN='/home/claude/work/npm/fonts/node_modules/'
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def serve():
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT)); threading.Thread(target=s.serve_forever,daemon=True).start(); return s.server_address[1]
def fontcss():
    c=open(FN+'@fontsource-variable/chiron-sung-hk/index.css').read().replace("'Chiron Sung HK Variable'","'Chiron Sung HK'").replace('url(./files/','url(https://fonts.gstatic.com/sung/')
    for w in(300,500,600): c+=open(FN+f'@fontsource/barlow-semi-condensed/latin-{w}.css').read().replace('url(./files/','url(https://fonts.gstatic.com/barlow/')
    return c
FC=fontcss()
def route(r):
    u=r.request.url
    if 'maplibre-gl@' in u: return r.fulfill(path=ML+u.split('/dist/')[1],content_type='text/css' if u.endswith('css') else 'text/javascript')
    if 'fonts.googleapis' in u: return r.fulfill(body=FC,content_type='text/css')
    if 'gstatic.com/sung/' in u: return r.fulfill(path=FN+'@fontsource-variable/chiron-sung-hk/files/'+u.split('/sung/')[1],content_type='font/woff2',headers={'access-control-allow-origin':'*'})
    if 'gstatic.com/barlow/' in u: return r.fulfill(path=FN+'@fontsource/barlow-semi-condensed/files/'+u.split('/barlow/')[1],content_type='font/woff2',headers={'access-control-allow-origin':'*'})
    return r.abort()
class Sess:
    def __init__(s,w=390,h=844,dpr=2,mobile=True,dark=False,rm=True,hash='',base=None):
        s.port=serve(); s.p=sync_playwright().start(); s.b=s.p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
        s.c=s.b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,is_mobile=mobile,has_touch=mobile,color_scheme='dark' if dark else 'light',reduced_motion='reduce' if rm else 'no-preference')
        s.g=s.c.new_page(); s.log=[]; s.g.on('console',lambda m:s.log.append(m.type+': '+m.text[:300])); s.g.on('pageerror',lambda e:s.log.append('PAGEERR '+str(e)[:600]))
        s.g.route(re.compile(r'^https://'),route); s.g.route(re.compile(r'/index\.html$'),lambda r:r.fulfill(body=open(ROOT+'/index.html',encoding='utf-8').read().replace('\n}\n</script></body>','\n;window.__e=c=>eval(c)\n}\n</script></body>') ,content_type='text/html')); s.t=time.time(); s.g.goto(f'http://127.0.0.1:{s.port}/index.html{hash}',wait_until='domcontentloaded')
    def wait(s,ms): s.g.wait_for_timeout(ms)
    def shot(s,n,**k): s.g.screenshot(path=f'/home/claude/work/shots/{n}.jpg',type='jpeg',quality=82,**k)
    def ev(s,js): return s.g.evaluate('c=>window.__e(c)',js)
    def end(s):
        for l in s.log[:14]: print(l)
        s.b.close(); s.p.stop()
