from PIL import Image, ImageTk
import os
import numpy as np
import matplotlib.pyplot as plt
import tkinter as tk
from scipy.fftpack import dct, idct

street= Image.open('./street.png')
taille_octets_init= os.path.getsize('street.png')

street.save("image_compressée90.jpg", format="JPEG", quality=90)
street.save("image_compressée10.jpg", format="JPEG", quality=10)
street90= Image.open('./image_compressée90.jpg')
street10= Image.open('./image_compressée10.jpg')

taille_octets = os.path.getsize('image_compressée90.jpg')
print(f"rapport de compression 90 : {taille_octets_init / taille_octets}")

taille_octets = os.path.getsize('image_compressée10.jpg')
print(f"rapport de compression 10: {taille_octets_init / taille_octets}")

plt.figure()
plt.subplot(1,2,1)
plt.imshow(street90)
plt.title('facteur 90')
plt.subplot(1,2,2)
plt.imshow(street10)
plt.title('facteur 10')
plt.legend


#fin seance 2

r_img = np.asarray(img[:, :, 0])
r_img.shape ('diff')

#cc: les difference se situent au niveau du contour des objets: diminuer les frequences fait flouter les bords et les conteurs
#et aussi une autre remarque: on voit le decoupage de nos blocs, comme on traite l'image par blocs donc on perd la continuité de l'information de bloc en bloc 
#la compression par blocs permet de realiser des taches mais si on zoom on peut voir les blocs