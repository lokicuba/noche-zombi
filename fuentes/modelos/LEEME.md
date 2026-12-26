# Cómo se hicieron los modelos

Hace falta Python con el paquete `bpy` (Blender 5.3.1). Se ejecuta desde esta carpeta; el resultado queda en `out/`.

- `python gen.py`: generador (`generador.glb`)
- `python bar.py`: barricada (`barricada.glb`)
- `python pinta.py entrada.glb salida.glb tipo`: añade sombras, mugre y sangre a un modelo. Tipos: `zombi`, `sup` (superviviente), `kit` (armas y objetos).

`pinta.py` se aplica una sola vez sobre el modelo original. Los originales sin pintar están en el historial de git, en el commit `cdaded9`, carpeta `assets/models`.

- `python jefe.py zombie_chubby_original.glb 1024`: El Carnicero (`zombie_jefe.glb`). Parte del zombi gordo sin pintar (commit `cdaded9`) y conserva su esqueleto y sus animaciones.
- `LIB=. SAM=10 python escena.py 2048`: decorado de los tres mapas (`escena.glb`), 14 piezas con una sola textura.
- `python aligera.py props_anterior.glb props.glb`: reduce los triángulos de los objetos pesados. Se aplica una sola vez, sobre el `props.glb` del commit `91b54ce`.
- `python zombis.py zombie_chubby_original.glb policia` (o `corredor`, `enfermera`): zombis hechos a partir de los dibujos `ref_zombi_*.png`. Solo necesita numpy y Pillow. Usa el esqueleto y las animaciones del zombi gordo sin pintar (commit `cdaded9`). El resultado queda en `out/`, que debe existir.
