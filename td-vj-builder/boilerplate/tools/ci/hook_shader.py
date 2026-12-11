#!/usr/bin/env python3
"""hook_shader.py — gancho de Claude Code (PostToolUse en Edit / Write): al editar un .frag / .glsl lo compila
con tools/ci/validar_shaders.py. Si compila, silencio; si no, le regresa a Claude el error con la linea
(salida 2 = el texto de stderr le llega a Claude como aviso). Configurado en .claude/settings.json.
"""
import json
import os
import subprocess
import sys

try:
    datos = json.load(sys.stdin)
except Exception:
    sys.exit(0)
entrada = datos.get('tool_input') or {}
respuesta = datos.get('tool_response') or {}
ruta = entrada.get('file_path') or (respuesta.get('filePath') if isinstance(respuesta, dict) else None) or ''
if not ruta.lower().endswith(('.frag', '.glsl', '.vert')) or not os.path.exists(ruta):
    sys.exit(0)
validador = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'validar_shaders.py')
r = subprocess.run([sys.executable, validador, ruta], capture_output=True, text=True, encoding='utf-8', errors='replace')
if r.returncode == 1:
    errores = [l.strip() for l in r.stdout.splitlines() if l.strip().startswith(('linea', '[X]'))]
    sys.stderr.write('El shader no compila (glslang, igual que en TD):\n' + '\n'.join(errores[:15]) + '\n')
    sys.exit(2)
sys.exit(0)        # compila, o no hay glslang en esta compu: no estorba
