# parte reutilizable de main5.js: modelos, personajes, luces, exportador a Blender
s=open('/home/claude/arqtest/main5.js').read()
LIB=s[:s.index('// ===== planos')]
SOL=s[s.index('const solids='):s.index('// mudanza de la casa')]
EXPO=s[s.index('window.EXP='):s.index('window.TT=')]
