#!/bin/bash
# Junta los cuadros de un short vivo y lo monta: vivos_montar.sh <id> "<corridas>" . Deja mp4, jpg y control en s/. Solo en GitHub Actions (usa GH_TOKEN y GITHUB_REPOSITORY).
set -eo pipefail; ID=$1; export SALIDA_R=$PWD/m; rm -rf z zz m s; mkdir -p m s; S=truco3d/duo/vivos.sh
for n in $2; do gh run download $n -R $GITHUB_REPOSITORY -p "vv-$ID-*" -D z/$n || true; for d in z/$n/*/; do [ ! -d $d ] || cp -rlf $d/. m/; done; done
$S $ID probar; $S $ID montar; $S $ID portada; mv m/$ID/$ID.mp4 m/$ID/$ID.jpg s/
python3 truco3d/truco.py control s/$ID.mp4 --hoja s/problemas_$ID.jpg | tee s/control_$ID.txt || true
$S $ID guion $PWD/s/guion_$ID.json; pip install -q faster-whisper && python3 truco3d/duo/vivos_oir.py s/$ID.mp4 s/guion_$ID.json 2>/dev/null | tee s/oido_$ID.txt || true          # las voces, transcriptas y comparadas con el guion
cp m/$ID/mezcla.json s/mezcla_$ID.json          # línea por línea, cuánto más fuerte es la voz que el fondo y los efectos
F=$(python3 -c "import json; print('salon' if '$ID'.startswith('MUNDIAL') else 'bodegon')")          # segunda escucha, aparte de la mezcla: earshot oye el fondo solo y el video terminado
(pip install -q "torch>=2.6" --index-url https://download.pytorch.org/whl/cpu && pip install -q "earshot[listen] @ git+https://github.com/Leonxlnx/earshot" "librosa>=0.10") >/dev/null 2>&1 && {
  echo "== fondo solo ($F)"; earshot describe truco3d/sonidos/$F.wav; earshot match truco3d/sonidos/$F.wav "the murmur of an audience in a large indoor hall" --alts "a busy restaurant with clinking dishes" "street traffic" "rain falling" "a forest with birds"; earshot realness truco3d/sonidos/$F.wav
  for x in truco3d/sonidos/pruebas/*.wav; do [ -e $x ] && { echo "== $x"; earshot describe $x | head -14; earshot match $x "the murmur of an audience in a large indoor hall" --alts "a busy restaurant with clinking dishes" "a cow mooing" "footsteps on a wooden floor"; }; done
  ffmpeg -y -loglevel error -i s/$ID.mp4 -vn -ac 2 -ar 48000 a.wav; echo "== video terminado"; earshot measure a.wav; earshot timeline a.wav --detail low; } > s/earshot_$ID.txt 2>&1 || true
# a la rama render-vivos-60, uno por vez (si otro short subió justo, se reintenta)
U="https://x-access-token:$GH_TOKEN@github.com/$GITHUB_REPOSITORY"; B=render-vivos-60
for k in 1 2 3 4 5 6; do
  rm -rf rama; git clone -q --depth 1 --single-branch -b $B "$U" rama 2>/dev/null || git init -q -b $B rama
  cp s/* rama/; cd rama; git config user.name shorts-bot; git config user.email shorts-bot@users.noreply.github.com; git add .; git commit -qm "$ID (sin publicar)"; if git push -q "$U" $B; then exit 0; fi; cd ..; sleep $((k * 7))
done; exit 1
