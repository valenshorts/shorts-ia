"""Duración de cada plano sin cargar Blender (sale de planos.py)."""
import ast, os
_t = ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "planos.py"), encoding="utf-8").read())
DUR = {k: v[0] for k, v in next(ast.literal_eval(n.value) for n in _t.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PLANOS").items()}
