import sys

import numpy as np
from PIL import Image, ImageOps
from sklearn.decomposition import PCA

def medirInclinacion(imagen, umbral=120):
	gris = np.array(ImageOps.exif_transpose(imagen).convert("L"))
	mascara = gris < umbral
	filas, columnas = np.where(mascara)
	
	if len(filas) < 2 or mascara.all():
		raise ValueError("Revisa la foto: no se ha podido separar el lapiz del fondo!")
	
	puntos = np.column_stack((columnas, -filas))
	modelo = PCA(n_components=1)
	modelo.fit(puntos)
	dimX, dimY = modelo.components_[0]
	angulo = np.degrees(np.arctan2(dimY, dimX)) % 180
	return angulo, mascara

if __name__ == "__main__":
	if len(sys.argv) != 2:
		sys.exit("Uso: python procesamiento.py ruta de la foto")
	with Image.open(sys.argv[1]) as imagen:
		angulo, mascara = medirInclinacion(imagen)
	Image.fromarray(mascara).save("mascara.png")
	print(f"Inclinacion: {angulo:.1f} grados")
