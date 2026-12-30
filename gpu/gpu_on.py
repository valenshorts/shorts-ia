"""Corre cualquier script de Blender (Cycles) en la placa, sin tocarlo.
Uso: blender -b -P gpu_on.py -- script.py [argumentos del script]
Justo antes de cada render pasa la escena a GPU (OptiX; si no hay, CUDA) y limpia el ruido con OpenImageDenoise en la placa."""
import bpy, os, sys
A = sys.argv[sys.argv.index('--') + 1:]
script = os.path.abspath(A[0])

def _placa():
    p = bpy.context.preferences.addons['cycles'].preferences
    if p.compute_device_type in ('OPTIX', 'CUDA') and any(d.use and d.type == p.compute_device_type for d in p.devices):
        return p.compute_device_type
    for t in ('OPTIX', 'CUDA'):
        try: p.compute_device_type = t
        except TypeError: continue
        p.get_devices(); hay = False
        for d in p.devices:
            d.use = d.type == t; hay |= d.use
        if hay:
            print('PLACA', t, [d.name for d in p.devices if d.use], flush=True)
            return t
    raise SystemExit('SIN PLACA: elegir GPU T4 en Colab')

def _gpu_render(*a, **k):
    _placa()
    for s in bpy.data.scenes:
        c = s.cycles
        if c.device != 'GPU': c.device = 'GPU'
        if c.use_denoising and c.denoiser != 'OPENIMAGEDENOISE': c.denoiser = 'OPENIMAGEDENOISE'
        if not c.denoising_use_gpu: c.denoising_use_gpu = True
    return bpy.ops.render.render(*a, **k)

src = open(script, encoding='utf-8').read()
assert 'bpy.ops.render.render(' in src, 'el script no renderiza directo: hay que adaptarlo'
src = src.replace('bpy.ops.render.render(', '_gpu_render(')
sys.argv = [script] + A[1:]
sys.path.insert(0, os.path.dirname(script))
exec(compile(src, script, 'exec'), {'__name__': '__main__', '__file__': script, '_gpu_render': _gpu_render})
