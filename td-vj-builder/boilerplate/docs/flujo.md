# Flujo de trabajo: git, CI, pendientes, lab y herramientas

_Parte de `CLAUDE.md` (dividido el 2026-12-01 para no cargar todo en cada sesion). Las reglas que aplican siempre estan en `CLAUDE.md`; aqui el detalle._

## Git, pendientes, CI y espejo de skills (2026-12-01)

- GIT: repo privado github.com/eltallerdepiyamas/boilerplate-td. El historial vive FUERA de Drive (`C:\Users\tiani\git-repos\BOILERPLATE_TD.git`; aqui solo hay un archivo `.git` que apunta ahi). En git va el texto (scripts, shaders, modulos, docs); el .toe y los medios se quedan en Drive (`.gitignore`). `core.autocrlf false`. Con otra sesion abierta en la plantilla: `git add` solo de los archivos propios. PENDIENTES = Issues del repo (etiquetas control · ia · ui · herramientas · show · por probar): `gh issue list --repo eltallerdepiyamas/boilerplate-td`; lo nuevo pendiente va ahi, no regado en este archivo. CI: `.github/workflows/shaders.yml` compila todos los shaders en cada push (`tools/ci/validar_shaders.py`; si un shader usa otra funcion de TD, agregarla a PRELUDIO). ESPEJO en el skill td-vj-builder (repo PUBLICO claude-skills): `python control/sincronizar_skills.py --merge` (solo lo commiteado, revisa privacidad, PR + merge y pull a ~/claude-skills; `--probar` no sube). Correrlo despues de cambios grandes. `~/.claude/skills` = `~/claude-skills` (los skills que Claude usa en esta compu).
- PRE-SHOW CHECK (`control/preshow_check.py`, solo lee, ~0.2 s): guardado (.toe cortado), errores, archivos que faltan o fuera de la carpeta, dispositivos, tipografias, audio (revisar_audio), resolucion (auditar_resolucion), rendimiento, MIDI, NDI / Spout, TEST PATTERN, MASTER, energia (bateria) y disco, con semaforo. Boton CHECK en la barra (`ui_preshow.py`, setup_ui.py lo corre): toque = revisa y abre la hoja; la pastilla se queda verde / ambar / rojo una hora. Reporte en `control/preshow_reporte.txt`. La prueba escena por escena sigue en `prueba_preshow.py` (esa si cambia la salida).

## Herramientas

- Herramientas: `control/ver_cadena_salida.py` (de donde sale lo que se ve en SHOW), `control/ver_fx_al_aire.py` (que FX de camara esta al aire: switch23), `control/salida_limpia.py`, `control/medir_pgl.py`.
- `actualizar_boilerplate.py` corre un paso por cuadro (como armar.py) e incluye build_all, MEZCLA y FX globales.

## Labs (2026-12-01)

- Se prueba en un LAB, nunca en el `.toe` de la plantilla. Un lab por tarea: `python control/nuevo_lab.py <nombre>` crea `01. FREELANCE/2026/_<NOMBRE>_LAB` (copia sin Backup / renders / exports / videos del artista / _referencia / git / ES_BOILERPLATE, con el `.toe` numerado mas alto completo como `<NOMBRE>_LAB.toe`). `--sin-video` (164 MB menos), `--local` (C:/labs, fuera de Drive). Despues abrir el `.toe` y correr `armar.py` o `actualizar_boilerplate.py`.
- Por que: con tres sesiones en el mismo UI_LAB la UI se veia encimada mientras otra la rehacia y TD crasheo.
- Llevar cambios: `python control/llevar_al_lab.py <lab>` (plantilla -> lab) y `--traer` (lab -> plantilla). Guarda la huella de cada archivo en `<lab>/.lab_base.json`; copia lo que el otro lado no edito (o que es una version vieja que tuvo en git) y lista los CHOQUES (los dos cambiaron) sin tocarlos; `--forzar <archivo>`, `--probar`.

## Shaders: revision al momento (2026-12-01)

- glslang en esta compu: `C:\Users\tiani\tools\glslang\bin\glslang.exe` (release 16.6.0 de KhronosGroup). `python tools/ci/validar_shaders.py [archivo]` compila igual que TD (preludio con sTD2DInputs, vUV, TDOutputSwizzle...) aqui y en GitHub.
- Gancho de Claude Code (`.claude/settings.json` -> `tools/ci/hook_shader.py`): cada vez que Claude edita un `.frag` / `.glsl`, se compila; si no compila, Claude ve el error con la linea antes de tocar TD. Sin glslang en la compu, no estorba.
