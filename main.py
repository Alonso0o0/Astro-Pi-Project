from iss_speed import speed
import subprocess
import os
import re
import math
url = "E:\programacion\\astropi\\medidorfotos\\fotos"
os.chdir(url)
nombres_fotos =  subprocess.run("dir",  shell=True, capture_output=True, text=True)

nombres_fotos = re.findall(r"photo[a-zA-z0-9.-_]*.jpg", nombres_fotos.stdout)
print(nombres_fotos)
velocidades = 0
for i in range(len(nombres_fotos)-1):
    velocidades+=speed((url+"/" + nombres_fotos[i], url+"/" + nombres_fotos[i+1]) )

print("velocidad media:", velocidades/(len(nombres_fotos)-1))