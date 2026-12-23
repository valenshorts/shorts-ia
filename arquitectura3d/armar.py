# armar.py CARPETA : biblioteca + escena -> b.js + index.html
import sys,subprocess,os
sys.path.insert(0,'/home/claude/arqtest');from lib import *
d=sys.argv[1];X=EXPO.replace("HY:f(c.HY)","HR:f(window.HR||0),ex:f(c.o.ex||0),HX:f(window.HX||0),HY:f(c.HY)")
open(d+'/main.js','w').write(LIB+SOL+open(d+'/escena.js').read()+X+"\nwindow.OK=1;")
r=subprocess.run(['npx','esbuild',d+'/main.js','--bundle','--minify','--outfile='+d+'/b.js','--log-level=warning'],cwd='/home/claude/arqtest');assert r.returncode==0
open(d+'/index.html','w').write('<meta charset=utf8><style>body{margin:0}#g{width:720px;height:1280px}</style><div id=g></div><script src=words.js></script><script src=b.js></script>')
