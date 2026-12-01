# ctl_gostream

Control del switcher **OSEE GoStream** (Duet SDI, Deck, Duet 8 ISO) desde el Stream Deck XL y AUTOCORTE desde TD.

## 1 · Stream Deck XL (sin TD)
1. Conexion: lo mas simple es **el cable USB**. El GoStream crea su propia red por USB (Windows ve una tarjeta "UsbNcm Host Device", 172.28.53.x) y queda en **172.28.53.130** — sin router ni IPs a mano (probado con un Duet SDI, firmware 2.4.1). Por cable de red tambien sirve: la IP que diga Switcher Info, en la misma red que la compu. Va en `proyecto.json` → `"gostream": {"ip": ..., "entradas": 4}`.
2. Fuera de TD, despues de `gen_companion_xl.py` (que rehace el archivo): `python control/gen_companion_gostream.py`.
   Agrega a `control/streamdeck_xl.companionconfig` la conexion con el modulo oficial **osee-gostream-series** (puerto 19010) y la pagina **SWITCHER**:
   - fila 1: PGM IN1..IN4 · NEGRO (rojo = al aire) · VIDEO MAP de HDMI 1 (PGM · PVW · MULTI) · VOLVER
   - fila 2: PVW IN1..IN4 · NEGRO (verde = preview) · VIDEO MAP de HDMI 2
   - fila 3: CUT · AUTO · MIX · DIP · WIPE · FTB · PREV
   - fila 4: AUTOCORTE · SIGUIENTE · CADA - / + · AL AIRE (de TD) · VIDEO MAP de STREAM (Streaming / Rec / UVC)
3. Importar en Companion (Import / Export) el archivo **completo** `streamdeck_xl.companionconfig`: la pagina 1 es el MENU (de ahi se elige) y SWITCHER / VVEB van al final. No importar solo la pagina SWITCHER: Companion se queda con SWITCHER como pagina 1 y sin el MENU. Companion necesita el modulo **OSEE: GoStream_Series 2.0.0**; si no lo baja solo ("fetch failed" en el log), Modules → Import module package → `control/osee-gostream-series-2.0.0.tgz` (va en la plantilla para instalarlo sin internet).

**En otra compu o laptop:** nada cambia. Por USB la IP la pone el GoStream (siempre 172.28.53.130) y TD le habla a Companion en 127.0.0.1. Solo hay que tener Companion con el modulo (paso 3) y su OSC en el puerto 12321 (Settings → Protocols, viene prendido). La IP solo cambia si se conecta por cable de red: entonces es la del router del lugar.

El VIDEO MAP no tiene feedback en el modulo de Osee: el boton encendido es el ultimo que se toco desde Companion (si se cambia desde el software de Osee, no se entera).

## 2 · Autocorte desde TD (este modulo)
`proyecto.json` → `"modulos": {"ctl_gostream": true}`. TD no le habla al GoStream: le aprieta a Companion los botones de SWITCHER por OSC (`/location/<pag>/<fila>/<col>/press`, puerto de Companion 12321); `control/gostream.json` dice donde quedo cada boton.
Hub → **Switcher**: AUTOCORTE · Cortar ya · Cada (s) ± variacion · cortar en el kick · corte directo o PVW + AUTO · que entradas rotan y en que orden.
Companion necesita el servicio OSC prendido (Settings → OSC, puerto 12321).

## Quitarlo
`modulos/ctl_gostream/desinstalar.py` (no toca Companion).
