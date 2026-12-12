"""Gabung parts.html topik baharu dengan enjin animasi (dari air/index.html).
Guna: python3 bina.py <folder> "<#N · TOPIK>" "<Tajuk tab>"   (perlu <folder>/parts.html)"""
import re, sys
folder, pill, tabtitle = sys.argv[1:4]
air = open('air/index.html').read().split('\n')
parts = open(f'{folder}/parts.html').read()
def sec(name): return re.search(f'<!--{name}-->\n(.*?)<!--/{name}-->', parts, re.S).group(1)
def lines(a, b): return '\n'.join(air[a-1:b])
L = lambda pat: next(i+1 for i, l in enumerate(air) if pat in l)
head = lines(1, L('SCENE 1 : HOOK')-1).replace('#1 · AIR', pill).replace('Diet Tips #1 · Air', tabtitle)
out = '\n'.join([head, sec('SCENES'),
  lines(L('<div id="cap"'), L('<script>')),
  lines(L('<script>')+1, L('/* ---------- build DOM')-1),
  sec('JS'),
  lines(L('let capIdx=-1;'), L('/* ---------- scene timing')-1),
  '/* ---------- scene timing ---------- */', sec('UPD'),
  lines(L('function sceneEnv'), L('/* ---- scene updaters')-1),
  '/* ---- scene updaters ---- */', sec('UPDATERS'),
  lines(L('window.render=render;'), len(air))])
open(f'{folder}/index.html', 'w').write(out)
print('ok', folder)
