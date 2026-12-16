import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, ImageDraw, ImageOps
from procesamiento import medirInclinacion

print("-- Bienvenido!! -- \n")
#Esto lo hice mas que nada para que se muestre linea arriba del lapiz
def dibujarEje(imagen, mascara, angulo):
    filas, columnas = np.where(mascara)

    centro_x = columnas.mean()
    centro_y = filas.mean()

    largo = min(imagen.width, imagen.height) / 4
    radianes = np.radians(angulo)
    dx = largo * np.cos(radianes)
    dy = largo * np.sin(radianes)
    inicio = (centro_x - dx, centro_y + dy)
    fin = (centro_x + dx, centro_y - dy)

    marcada = imagen.copy()
    dibujo = ImageDraw.Draw(marcada)
    grosor = max(3, imagen.width // 200)
    dibujo.line([inicio, fin], fill="red", width=grosor)

    return marcada

st.title("Medicion de la inclinacion de un lapiz")
st.write(
	"El objetivo es calcular el angulo de un lapiz sobre una hoja blanca "
	" usando un transportador, y compararlo con el angulo medido en una "
	" condicion de iluminacion diferente. La aplicacion calcula el "
	" angulo de cada foto mediante PCA. \n"
	" En el experimento se comparo ese calculo observando cuanto "
	" varia el error entre las dos condiciones de luz."
) #lo escribi asi por comodidad mas que nada, porque seria bien largo el texto

try: ##use try por si hay error en el caso que no existen los csv
    datos = pd.read_csv("datos/mediciones.csv")
    tabla = pd.read_csv("resultados/comparacion.csv")
except FileNotFoundError:
    st.error(
        "No existen las mediciones! tenemos que ejecutar  python analisis.py para generar resultados/comparacion.csv"
    )
    st.stop()

promedios = tabla.groupby("umbral")["error_absoluto"].mean()
cantidades = tabla.groupby("umbral")["angulo"].count()

umbral_elegido = None
for valor in [90, 120, 150]:
    if cantidades[valor] == len(datos):
        if umbral_elegido is None or promedios[valor] < promedios[umbral_elegido]:
            umbral_elegido = valor

if umbral_elegido is None:
    st.error("Ningun umbral logro medir todas las fotos del experimento")
    st.stop()

medir, metodo, resultados = st.tabs(["Medir", "Método", "Resultados"])

# 1. primero probamos el calculo con una imagen
with medir:
    st.header("-- Medir una foto --")
    st.write(
        "Suba  una foto tomada desde arriba, con un lapiz negro o oscuro sobre "
        "una hoja blanca. El angulo se medira  desde la linea horizontal de la foto (angulo 0)!."
    )

    archivo = st.file_uploader(
        "Seleccione una imagen",
        type=["jpg", "jpeg", "png"]
    )

    if archivo is None:
        origen = "datos/lapiz_45_01.jpg"
        st.caption("Como demostracion se muestra una foto .jpg de un lapiz en angulo de 45.")
    else:
        origen = archivo

    try:
        with Image.open(origen) as original:
            imagen = ImageOps.exif_transpose(original).convert("RGB")
    except OSError:
        st.error("No se ha podido abrir la imagen. . .  Revise el archivo nuevamente porfavor.")
        st.stop()

    umbral = st.slider("Umbral de brillo", 1, 254, umbral_elegido)
    st.caption(
        "Al aumentar el umbral, mas píxeles pasan a formar parte de la mascara. "
        "El control permite ver como cambia la medicion sobre la misma foto."
    )

    marcada = None

    try:
        angulo, mascara = medirInclinacion(imagen, umbral)
    except ValueError as error:
        st.warning(str(error))
    else:
        marcada = dibujarEje(imagen, mascara, angulo)
        mascara_visible = mascara.astype("uint8") * 255

        st.metric("Inclinacion calculada:", f"{angulo:.1f} grados.")

        izquierda, derecha = st.columns(2)
        izquierda.image(marcada, caption="La linea roja indicara el eje calculado del lapiz.")
        derecha.image(mascara_visible, caption="En blanco aparecen los pixeles seleccionados.")


#2. Aqui deberia explicar  los datos, los calculos y el diseño
with metodo:
    st.header("-- ¿Como se obtiene el angulo? --")

    st.subheader("Datos y referencia")
    st.write(
        "Se tomaron siete fotos propias de un lapiz con referencias "
        "de angulos de 45, 90 y 120. Se usaron dos habitaciones distintas: una sin luz directa "
        "y otra con luz directa de la ventana, ademas como referencia, cada foto "
        "corresponde a un lapiz con un  angulo medido con un transportador."
    )

    st.subheader("Del lapiz a sus coordenadas")
    st.write(
        "Primero se convierte la foto a escala de grises, en la que cada pixel tiene "
        "un valor entre 0 y 255. Como el lapiz es mas oscuro que la hoja, "
        "se van a seleccionan los pixeles cuyo valor sea menor que el umbral y "
        "el resultado es una mascara que indicara cuales fueron seleccionados."
    )
    st.write(
        "El rol que tuvo NumPy fue obtener la fila y la columna de cada pixel seleccionado. "
        "La columna se usa como coordenada x, ademas que para la coordenada y se cambia "
        "el signo de la fila, ya que en la imagen las filas crecen hacia abajo."
    )

    st.subheader("¿Por que sirve y como la usamos PCA?")
    st.write(
        "Si observamos todos esos puntos, estos se extienden mucho mas a lo largo "
        "del lapiz que a lo ancho de este, y  usamo PCA para encontrar la direccion en la que, las "
        "coordenadas presentan mayor variacion. Esa primera direccion principal "
        "es la que usamos para dibujar el eje del lapiz."
    )
    st.write(
        "La funcion atan2 calcula el angulo de esa direccion respecto de la "
        "horizontal. Ademas el resultado se expresa entre los angulos 0  y menos de 180 grados, porque "
        "al dar vuelta la punta del lapiz deberia conservar la inclinacion de su eje."
    )

    st.subheader("Flujo de procesamiento")
    st.graphviz_chart("""
        digraph {
            node [shape=box]
            foto [label="Foto del lapiz"]
            gris [label="Escala de grises: matriz de intensidades"]
            mascara [label="Intensidad menor que el umbral: mascara"]
            puntos [label="Coordenadas de los pixeles seleccionados"]
            pca [label="PCA: direccion principal"]
            salida [label="Angulo en grados y eje sobre la foto"]

            foto -> gris -> mascara -> puntos -> pca -> salida
        }
    """)

    if marcada is not None:
        st.write("Asi es como se ve el proceso con la imagen y el umbral de la pestaña Medir: \n")
        paso1, paso2, paso3 = st.columns(3)
        paso1.image(imagen, caption="1. Foto original")
        paso2.image(mascara_visible, caption="2. Mascara")
        paso3.image(marcada, caption="3. Eje principal")

    st.subheader("Diseño del software: UML de componentes")
    st.graphviz_chart("""
        digraph {
            node [shape=component]
            app [label="app.py: Interfaz y presentacion"]
            proceso [label="procesamiento.py: Segmentacion y uso de PCA, NumPy y PIL"]
            analisis [label="analisis.py: Experimentacion y errores, ademas de uso de pandas, PIL y procesamiento.py"]
            csv [shape=note, label="comparacion.csv: resultados"]

            app -> proceso [style=dashed, label="usa"]
            analisis -> proceso [style=dashed, label="usa"]
            analisis -> csv [label="genera"]
            app -> csv [label="lee"]
        }
    """)


#3. Mostrar y explicar lo que entrego el server
with resultados:
    st.header("-- Resultados del experimento --")
    st.write(
        "Al tomar las fotos se fue  variando la iluminacion, y luego en el servidor "
        "UCN, cada foto se proceso con los umbrales 90, 120 y 150. "
        "Para evaluar cada medicion se calculo el error del angulo respecto al transportador, "
        "donde un valor menor indica que la medicion se acerca mas a la referencia real."
    )

    st.subheader("¿Que umbral funciono mejor?")
    resumen = pd.DataFrame({
        "Fotos medidas": cantidades,
        "Error promedio (medido en grados)": promedios.round(2)
    })
    st.dataframe(resumen)

    st.write(
        f"La aplicacion comienza con el umbral {umbral_elegido}, valor con el que se midieron las {len(datos)} fotos y se obtuvo "
        f"un error promedio de {promedios[umbral_elegido]:.2f} grados. "
        "Finalmente se eligio el menor promedio entre los umbrales que midieron todas las fotos del experimento."
    )

    st.subheader("¿Como vario el error entre habitaciones?")
    valor = st.selectbox(
        "Elige el umbral para comparar las fotos",
        [90, 120, 150],
        index=1
    )

    seleccion = tabla[tabla["umbral"] == valor]
    grupos = seleccion.groupby(["referencia", "condicion"])["error_absoluto"]

    comparacion_luz = pd.DataFrame({
        "Fotos medidas": grupos.count(),
        "Error promedio (medido en grados)": grupos.mean().round(2)
    })
    st.dataframe(comparacion_luz)
    st.caption(
        "Compara las habitaciones dentro del mismo angulo de referencia. "
        "La cantidad de fotos indica cuantas mediciones forman cada promedio."
    )

    st.subheader("Detalle por foto")
    st.dataframe(seleccion.round(1), hide_index=True)

    st.subheader("Discusion y conclusiones")
    st.write(
        "Con el umbral original de 120, ambas fotos de 45 grados dieron 44,4 grados. "
        "Para la referencia de 90 grados, el mayor error fue de 1,6 grados. "
        "Las mayores diferencias aparecieron en las fotos de 120 grados."
    )
    st.write(
        "A 120 grados, la foto de la habitacion con luz directa dio 137,1 grados con "
        "error de 17,1 grados y la foto de la pieza sin luz directa dio 133,3 grados con error de 13,3 grados,"
        " siendo esta ultima la medicion mas cercana a la referencia."
    )
    st.write(
        "En general, PCA permitio estimar y dibujar el eje del lapiz, aunque su  precision depende "
        "de que pixeles entran en la mascara y de cómo se alinea la cámara con la base del transportador. "
        "Al cambiar de habitacion tambien pudo variar el encuadre, por lo que estas fotos no permiten atribuir toda la "
        "diferencia a la luz, por lo que una mejora seria fijar el celular y el lapiz "
        "y repetir las mediciones cambiando unicamente la iluminacion."
    )

    st.subheader("Referencias")
    st.markdown(
        "- Fotografías y mediciones de referencia propias de Emiliano Toro.\n"
        "- [PCA en scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html)\n"
        "- [Documentación de NumPy](https://numpy.org/doc/stable/)\n"
        "- [Documentación de pandas](https://pandas.pydata.org/docs/)\n"
        "- [Documentación de Pillow](https://pillow.readthedocs.io/)\n"
        "- [Documentación de Streamlit](https://docs.streamlit.io/)"
    )
