from PIL import Image, ImageTk
import numpy as np
import matplotlib.pyplot as plt
import tkinter as tk
from scipy.fftpack import dct, idct


A=Image.open('./pool.tif')
implant= Image.open('./implant.bmp')
lezard= Image.open('./lezard.bmp')

# print(A)
# print(A.size)
# A.show()


# np.fromfile(input_file, dtype=np.uint8, count=Taille, offset)

plt.figure()
plt.imshow(lezard)


h= 288
w= 352
size= h*w
hlow= h//2
wlow= w//2
sizelow= hlow*wlow

Y=np.fromfile('./news30f.yuv', dtype=np.uint8, count= size, offset= 0)
U=np.fromfile('./news30f.yuv', dtype=np.uint8, count= sizelow, offset= size)
V=np.fromfile('./news30f.yuv', dtype=np.uint8, count= sizelow, offset= size+sizelow)

Y= Y.reshape(h,w)
U= U.reshape(hlow,wlow)
V= V.reshape(hlow,wlow)

U_res= np.zeros((h,w),dtype=np.uint8)
U_res[::2, ::2]= U
U_res[1::2, ::2]= U
U_res[::2, 1::2]= U
U_res[1::2, 1::2]= U


V_res= np.zeros((h,w),dtype=np.uint8)
V_res[::2, ::2]= V
V_res[1::2, ::2]= V
V_res[::2, 1::2]= V
V_res[1::2, 1::2]= V


## --------------------- CONVERTIR EN FLOAT --------------------- 
Y=Y.astype('float')
U_res= U_res.astype('float')
V_res= V_res.astype('float')

R= np.maximum(np.minimum(1.164*(Y-16)+ 1.596*(V_res-128),255),0)
G= np.maximum(np.minimum(1.164*(Y-16)- 0.813*(V_res-128)- 0.391*(U_res-128),255),0)
B= np.maximum(np.minimum(1.164*(Y-16)+ 2.018*(U_res-128),255),0)
#faire attention a garder les valeurs entre 0 et 255
#on peut faire np.clip ou np.minimum ou logique booléenne avec des multiplications R*(R>=0)*(R<256)+255.0*(R>=256))

img= np.stack((R,G,B), axis=2).astype('uint8')
# plt.figure()
# img.show()
#show result:
#Image.fromarray(img,mode="RGB").show()

def myentropy(img,interval):
    h_pillow=img.entropy()
    h=0
    # n, intensity = np.histogram(img, bins=256, range=(0, 256))
    n, intensity = np.histogram(img, bins=interval )

    somme= n.sum()
    p= n/somme
    p= p[p>0]
    logp= np.log2(p)
    h= -np.sum([p[i]*logp[i] for i in range(len(p))])
    print(f"My Entropie : {h:.15f}")
    #img.entropy(mask=None, extrema=None)
    print(f"Entropie de Pillow : {h_pillow:.15f}")
    plt.figure()
    plt.hist(np.asarray(img).ravel(),interval, color='gray')
    return h
# myentropy(implant,np.linspace(-0.5,255.5,257, endpoint=True))
# myentropy(lezard,np.linspace(-0.5,255.5,257, endpoint=True))

def ads(img):
    #ads: apport de dependance spatiale
    img=np.array(img,dtype= np.float32)
    D = np.zeros(img.shape)
    D[:, 0] = img[:, 0]
    D[:, 1:] = img[:, 1:] - img[:, :-1]
    return D

def reverse_ads(D):
    a= np.zeros(D.shape,dtype= np.float64)
    a[:, 0] = D[:, 0]
    for i in range(1, a.shape[1]):
        a[:, i] = a[:, i-1] + D[:, i]
    return a

# D= ads(lezard)

# plt.figure()
# plt.subplot(1,2,1)
# plt.imshow(D)
# plt.subplot(1,2,2)
# plt.imshow(reverse_ads(D), cmap='gray')





## --------------------------------- ##
##    DCT et DCT reverse: p17-p21
## --------------------------------- ##

root = tk.Tk()
root.title("Cliquez sur l'image pour obtenir les coordonnées")
tk_image = ImageTk.PhotoImage(lezard)

canvas = tk.Canvas(root, width=lezard.width, height=lezard.height)
canvas.pack()

# Afficher l'image sur le Canvas
canvas.create_image(0, 0, anchor=tk.NW, image=tk_image)
# Fonction appelée lors d'un clic
def on_click(event):
    x, y = event.x, event.y
    print(f"Clic détecté aux coordonnées : x={x}, y={y}")
    
# Associer le clic gauche de la souris à la fonction
canvas.bind("<Button-1>", on_click)
# Lancer la boucle principale Tkinter
root.mainloop()

compteur = {"val": 0}
def boucle():
    compteur["val"] += 1
    print(f"Tour {compteur['val']}")
    if compteur["val"] >= 2:
        root.destroy() # quitte mainloop après 2 tours
        
root.after(0, boucle)
root.mainloop()

matrice_luminance = np.array(lezard.quantization[0]).reshape((8, 8))
print(np.shape(matrice_luminance))

#les faible frequences ont plus de poids dans Q
#les hautes frequences
Q=[[16, 11, 10 ,16 ,24 ,40 ,51 ,61],[12,12,14,19,26,58,60,55],[14,13,16,24,40,57,69,56],[14,17,22,29,51,87,80,62],[18,22,37,56,68,109,103,77],[24,35,55,64,81,104,113,92],[49,64,78,87,103,121,120,101],[72,92,95,98,112,100,103,99]]
image_path='./cameraman.tif'
pil_image= Image.open(image_path)
img=np.asarray(pil_image)
q=99
#faible activite frequentielle
x = 48
y = 27
#forte activite frequentielle
# x = 139
# y = 64

# DCT 2D donnée en cours: appliquer la DCT sur les lignes puis sur les colonnes
def dct2(a):
    #Transformée en Cosinus Discrète
    return dct(dct(a.T, type=2, norm='ortho').T, type=2, norm='ortho')


def idct2(a):
    #Transformée en Cosinus Discrète Inverse
    return idct(idct(a.T, type=2, norm='ortho').T, type=2, norm='ortho')

def quality2alpha(q):
    if q<=50:
        alpha= 50/q
    else:
        alpha= (100-q)/50
    return alpha


def quantification(blk,q):
    alpha = quality2alpha(q)
    return np.fix(blk/alpha * Q)

def reverse_quantification(blk,q):
    alpha= quality2alpha
    return np.fix(blk*Q*alpha)

def process_block(img, x,y,q):
    block= img[y:y+8, x:x+8]
    block_fft= dct2(block)
    block_quantif= quantification(block,q)
    return block_quantif


def reverse_process(block_quantif,q):
    block_fft= reverse_quantification(block_quantif, q)
    block= idct2(block_fft)
    return block

def showblocks(blk1, blk2):
    plt.figure()
    plt.subplot(1,2,1)
    plt.imshow(blk1, cmap='gray')
    plt.subplot(1,2,2)
    plt.imshow(blk2, cmap='gray')




showblocks(img[y:y+8, x:x+8],reverse_process(process_block(img, x,y,q),q))