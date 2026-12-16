# Medición de la inclinación de un lápiz con PCA

Laboratorio 3 de Programación Científica, UCN. Autor: Emiliano Toro.

La aplicación mide la inclinación de un lápiz oscuro sobre una hoja blanca. Obtiene las coordenadas de los píxeles oscuros y usa la primera componente principal para estimar el eje del lápiz. La línea roja muestra su dirección. El ángulo se mide respecto de la horizontal de la foto.

## Ejecutar la aplicación

Descarga o realiza clonacion de el repositorio y abre una terminal en la carpeta que contiene `app.py`. Para usar un entorno virtual en Windows, ejecuta en PowerShell:

```powershell
py -m venv .venv
python -m pip install --only-binary=:all: numpy pandas pillow scikit-learn streamlit graphviz
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Abre la dirección local que indique Streamlit. En **Medir** puedes subir una foto JPG, JPEG o PNG con cualquier nombre, cambiar el umbral y observar la máscara y el eje del lápiz. **Método** explica el procesamiento y el diseño del programa. **Resultados** muestra los datos del experimento.

## Reproducir el experimento en Linux

El desarrollo y la experimentación se realizaron en el servidor de la UCN. Desde la carpeta del proyecto:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: numpy pandas pillow scikit-learn streamlit graphviz
mkdir -p resultados
python analisis.py
```

El análisis lee las siete fotos y sus referencias desde `datos/` y genera `resultados/comparacion.csv`. La aplicación lee ese archivo al iniciar. Para medir una sola foto con el umbral original de 120 se puede ejecutar `python procesamiento.py datos/lapiz_45_01.jpg`.

## Datos y resultados

Las siete fotografías son propias. Se usó un transportador para establecer referencias de 45°, 90° y 120°. Se tomaron fotos en dos habitaciones con distinta iluminación y se procesó cada imagen con tres umbrales de intensidad.

| Umbral | Fotos medidas | Error angular promedio |
|---:|---:|---:|
| 90 | 7 | 4,65° |
| 120 | 7 | 4,82° |
| 150 | 7 | 9,66° |

Se seleccionó el umbral 90 por obtener el menor error promedio en estas siete fotos. El encuadre pudo variar al cambiar de habitación, de modo que la diferencia entre dos mediciones no puede atribuirse únicamente a la iluminación.
