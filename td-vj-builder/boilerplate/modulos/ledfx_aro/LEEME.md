# ledfx_aro

ARO de segunda capa (Casa Bacardi x Corona Capital, 2026-11-21). Aro de luz en la orilla de cada bocina con un arco que gira
al tempo (`tempo_lib.fase`), desfasado entre bocinas. Va entre `respira_led` y `mascara` (orden 60, tag ledfx,
on_par `Aroon`, var_par `Aromodo`). Pagina **Aro**. Se instala APAGADO y fuera de la rotacion (`Capaaro`).

- Formas (`Aromodo`): giro, alternado, varios (`Aroarcos`), kick, doble, crece, persecucion, dos tintas y v3 limpias:
  **segmentos** (aro punteado), **marcas** (rayitas tipo reloj), **trazo** (un segmento que salta por tiempo).
  auto_capa (con Capavariar) solo elige las limpias. Grosor minimo 0.035 en las limpias (en una bocina de ~320 px algo
  mas fino no se ve). Radio recomendado 0.88 (adentro del borde suave de la mascara).
- Compila primero en una copia; re-instalar conserva los ajustes. `QUITAR = True` lo saca de la cadena.
- Despues: `slices_acabado` re-aplica intensidad global y blanco de efectos (este instalador los pisa).
