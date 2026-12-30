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

class _Render:
    """bpy.ops.render, pero render() sale por la placa. Vale tambien para los modulos que importe el script."""
    def __getattr__(self, n): return getattr(_ops.render, n)
    def render(self, *a, **k):
        _placa()
        for s in bpy.data.scenes:
            c = s.cycles
            if c.device != 'GPU': c.device = 'GPU'
            if c.use_denoising and c.denoiser != 'OPENIMAGEDENOISE': c.denoiser = 'OPENIMAGEDENOISE'
            if not c.denoising_use_gpu: c.denoising_use_gpu = True
        return _ops.render.render(*a, **k)

class _Ops:
    render = _Render()
    def __getattr__(self, n): return getattr(_ops, n)

_ops = bpy.ops
bpy.ops = _Ops()
src = open(script, encoding='utf-8').read()
sys.argv = [script] + A[1:]
sys.path.insert(0, os.path.dirname(script))
exec(compile(src, script, 'exec'), {'__name__': '__main__', '__file__': script})
