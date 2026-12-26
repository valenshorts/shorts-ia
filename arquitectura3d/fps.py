# cuadros por segundo del video: 60 salvo que su conf.py diga FPS=30 (los cuatro primeros). ARQ_FPS manda, para pruebas.
import os,re
ANCHO,ALTO=1080,1920
def fps(d):
    if os.environ.get('ARQ_FPS'):return int(os.environ['ARQ_FPS'])
    m=re.search(r'^FPS\s*=\s*(\d+)',open(d+'/conf.py',encoding='utf8').read(),re.M);return int(m[1]) if m else 60
