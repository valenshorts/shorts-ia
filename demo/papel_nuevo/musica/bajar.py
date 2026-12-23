import subprocess,hashlib,json,re
N=open('nombres.txt',encoding='utf8').read().split('\n')
Q=["Swingin' Richards","High on Loungin","Make Funk.mp3","John Bartmann - Secret Agent Rock","Balkan Gypsy Party.mp3","John Bartmann - Bouncy Gypsy Beats","John Bartmann - Robot Gypsy Jazz","Ghost_Surf_Rock","Ghost Surf Rock","Western ShowDown","Cumbia 2005","ice cream truck reggae.mp3","Shake Dem Hips","Pirates_libertaires","Pirates libertaires","Dirty_shoes_blues","_The_Swamp","HoliznaCC0 - Rock n","Piss Drunk","Lost In The Jungle","Breeze_Funk","Sambaal","jungle-ruins","tick-tick-boom","Goodbye_circus","_05_-_Surfing","Bohemian Groove","Kretzmann","HoliznaCC0 - Punk","Back In The 80s","Oginiland","Walk_That_Dog","White Trash Blues","50 Over The Speed","Great Marching Band","BugaBlue"]
S={}
for q in Q:
    m=[n for n in N if q.lower() in n.lower()]
    if m: h=hashlib.md5(m[0].encode()).hexdigest()[:8]; S[h]=m[0]
    else: print('no',q)
json.dump(S,open('sel.json','w'),ensure_ascii=False,indent=0)
import urllib.parse,concurrent.futures as F
def g(kv):
    h,n=kv; u='https://raw.githubusercontent.com/SoundSafari/CC0-1.0-Music/main/'+urllib.parse.quote(n); r=subprocess.run(['curl','-sfL','-m','120','-o',f't/{h}.mp3',u]); return h,n,r.returncode
with F.ThreadPoolExecutor(4) as e:
    for r in e.map(g,S.items()): 
        if r[2]: print(r)
