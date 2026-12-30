#!/bin/bash
# Deja listo un Colab con placa: Blender 5.3.1 en /content/b5 y gpu_on.py en /content. Se puede repetir.
set -e; cd /content
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || { echo "SIN PLACA: Entorno de ejecucion > Cambiar tipo > GPU T4"; exit 1; }
curl -fsSL https://raw.githubusercontent.com/valenshorts/shorts-ia/main/gpu/gpu_on.py -o gpu_on.py
[ -x b5/blender ] || { mkdir -p b5; wget -q https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz -O b5.tar.xz; tar xf b5.tar.xz -C b5 --strip-components=1; rm b5.tar.xz; }
b5/blender --version | head -1; echo LISTO
