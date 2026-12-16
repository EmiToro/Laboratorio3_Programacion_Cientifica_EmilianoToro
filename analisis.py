import pandas as pd
from PIL import Image
from procesamiento import medirInclinacion


datos = pd.read_csv("datos/mediciones.csv")
resultados = []

for umbral in [90, 120, 150]:
	for  i in range(len(datos)):
		foto = datos["foto"].iloc[i]
		referencia = datos["referencia"].iloc[i]
		condicion = datos["condicion"].iloc[i]
		ruta = "datos/lapiz_" + foto + ".jpg"
		
		with Image.open(ruta) as imagen:
			try:
				angulo, mascara = medirInclinacion(imagen, umbral)
				diferencia = abs(angulo - referencia)
				error = min(diferencia, 180 - diferencia)
			except ValueError:
				print(f"No se pudo medir la foto {foto} con el umbral: {umbral}")
				angulo = None
				error = None

		resultados.append([foto, referencia, condicion, umbral, angulo, error])
columnas = ["foto", "referencia", "condicion", "umbral", "angulo", "error_absoluto"]
tabla = pd.DataFrame(resultados, columns=columnas)
tabla.to_csv("resultados/comparacion.csv", index=False)


print("\n Resultados con el umbral original de 120")
original = tabla[tabla["umbral"] == 120]
print(original[["foto", "referencia", "angulo", "error_absoluto"]].round(1))

print("\n Error promedio por umbral")

promedios = tabla.groupby("umbral")["error_absoluto"].mean()
print(promedios.round(2))

print("\n Cantidad de fotos medidas por umbral")
cantidades = tabla.groupby("umbral")["angulo"].count()
print(cantidades)
