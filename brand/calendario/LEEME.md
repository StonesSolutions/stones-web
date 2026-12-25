# Tablero del plan semanal de contenido

`tablero.py` dibuja en una sola imagen el plan de la semana de STONES BUSINESS GROUP: el blog PUNTA DE LANZA (blanco y negro) y las piezas de STONES (jade y oro).

```bash
pip install pillow playwright --break-system-packages   # usa el Chrome del sistema; no descarga navegador
python3 tablero.py semana.json plan-semanal.jpg
```

- El formato de `semana.json` está explicado al inicio de `tablero.py`; `ejemplo.json` es una semana completa.
- Miniaturas: si una pieza trae `miniatura` (ruta o URL), se usa esa. Si es de PUNTA DE LANZA y no trae, se usa la portada de su sección de la carpeta indicada en `portadas` (`portadas_v4` son las que están publicadas; `portadas_bn` es la propuesta en blanco y negro). Si no hay nada, se dibuja el hueco «Pieza por producir».
- Estados: `publicada`, `programada`, `lista`, `producir`, `portada`.
- Tipografía: Poppins de `brand/fonts`.

Reglas de marca que el tablero y todo el contenido respetan: STONES y STONES BUSINESS GROUP siempre en mayúsculas, el blog se escribe PUNTA DE LANZA y la metodología STEP BY STEP; lo de STONES va en verde jade (#036D4C) o dorado (#D5B84F) y lo de PUNTA DE LANZA en blanco o negro.

## Dónde están las piezas ya producidas

Cada semana producida tiene su carpeta en `brand/contenido/<primer día>_al_<último día>/`, con las piezas finales por fecha y un `plan.json` que ya trae la `miniatura` de cada una (rutas relativas a `brand/`). Al armar el plan de una semana:

1. Revisa si hay carpetas en `brand/contenido/` que cubran esos días y toma de su `plan.json` el título, el formato, el estado y la miniatura de cada pieza.
2. Para los días que no tengan pieza producida, usa lo que diga la hoja «Programación» y deja que el tablero ponga la portada de la sección o el hueco «Pieza por producir».
3. Corre el tablero desde `brand/` para que las rutas relativas funcionen: `python3 calendario/tablero.py <semana.json> <salida.jpg>`.

Semanas producidas hasta ahora: `contenido/2027-01-01_al_2027-01-07/` (del 1 al 7 de enero de 2027; nada programado, falta la autorización de Raúl).
