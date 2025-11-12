from exif import Image
from datetime import datetime,time
import cv2
import functools
import math

def get_info(imagen):
    with open(imagen, "rb") as image_file:
        img = Image(image_file)
        img.get_all()
        return img.get_all()
    
def calc_intervalo(imagenes:tuple):
    
    ti = datetime.strptime(get_info(imagenes[0])["datetime"], "%Y:%m:%d %H:%M:%S")
    tf = datetime.strptime(get_info(imagenes[1])["datetime"],"%Y:%m:%d %H:%M:%S")

    intervalot = tf-ti
    return intervalot.seconds
def convert_to_cv(image):
    return cv2.imread(image,0)

def find_key_points(image1, image2, feature_number,prints):
    orb = cv2.ORB_create(nfeatures = feature_number)
    keypoints_1, descriptors_1 = orb.detectAndCompute(image1, None)#keypoint 
    keypoints_2, descriptors_2 = orb.detectAndCompute(image2, None)
    if prints:
        print(descriptors_1)
    return keypoints_1, descriptors_1 ,keypoints_2, descriptors_2

#calculamos coincidencias por fuerza bruta (con una libreria que entienda la informacion de los keypoints)
def calculate_matches(descriptors_1,descriptors_2):
    brute_force = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)#inicializamos el objeto
    matches = brute_force.match(descriptors_1, descriptors_2)#buscamos match
    matches = sorted(matches, key=lambda x: x.distance)
    return matches#puntos parecidos


def print_matches(image1,image2,k1,k2,matches):
    match_img = cv2.drawMatches(image1,k1,image2,k2,matches[:100], None)
    resize = cv2.resize(match_img, (1600,600), interpolation = cv2.INTER_AREA)
    cv2.imshow("matches", resize)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

def fetch_matching_coordinates(k1,k2,matches):
    c1,c2 = [],[]
    for match in matches:
        image_1_idx = match.queryIdx
        image_2_idx = match.trainIdx
        (x1,y1) = k1[image_1_idx].pt
        (x2,y2) = k2[image_2_idx].pt

        c1.append((x1,y1))
        c2.append((x2,y2))
    return c1, c2

def calculate_distance(c1,c2):
    distances = []
    #en x,y
    for i,coor in enumerate(c1):
        x,y = c2[i][0]-c1[i][0], c2[i][1]-c1[i][0]
        distances.append((x,y))
    #usamos pitagoras:
    return list(map(lambda x: math.sqrt(x[0]**2 + x[1]**2), distances))

def calculate_speed_in_kms(distancia_escalada, GSD, intervalo):
    distancia = distancia_escalada * GSD / 100000
    speed = distancia / intervalo
    return speed
def calc_velocidadtierra(imagen1,imagen2,prints):
    periodo_tierra = time(23,56,4).second
    
    angle1 = get_info(imagen1)["gps_latitude"]
    angle2 = get_info(imagen2)["gps_latitude"]
    if prints:
        print(get_info(imagen2))
        print(angle1, angle2)
    return 0
def speed(imagenes:tuple, prints = False, print_img = False):
    #ver el tiempo entre la toma de las dos imagenes
    intervalo = calc_intervalo(imagenes)
    if 0<intervalo>100:
        print("fotos de tiempos muy distantes")
        return False
    k1,d1,k2,d2 = find_key_points(*map(convert_to_cv, imagenes), 1000,prints)
    matches = calculate_matches(d1,d2)
    if print_img:
        print_matches(*map(convert_to_cv, imagenes), k1,k2, matches)#si se quieren combrobar los matches
    c1,c2 = fetch_matching_coordinates(k1,k2,matches)
    distances = calculate_distance(c1,c2)
    #hacemos la media
    average_distance = int(functools.reduce(lambda total, new: total+new, distances)) / len(distances)
    velocidad_tierra = calc_velocidadtierra(*(imagenes),prints)
    #calculamos la velocidad: v = d/t para saber d tenemos que saber cuantos km representa una unidad de nuestra distancia el GSD nos da esa informacione en cm/pixel (es: 12648)
    velocidad = calculate_speed_in_kms(average_distance, 12648, intervalo) - velocidad_tierra
    if prints:
        print(c1[1], c2[1])
        print(distances[90:100])
        print(average_distance)
    print(
f"""
__________________________________
|                                 |
|La velocidad es: {str(velocidad)[0:10] + "km/s" + " "*3}|
|_________________________________|
"""

)
    return velocidad




