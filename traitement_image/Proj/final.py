import matplotlib.pyplot as plt

from matplotlib import cm
from matplotlib.colors import ListedColormap
import random as rand


#plt.ginput(2) function, which pauses execution until you click twice on the image and returns the (x, y)

import numpy as np
import scipy.signal
from random import randrange
import time; start_time = time.time()


A= ['BBBNNBN','BBNNBBN','BBNBBNN','BNNNNBN','BNBBBNN','BNNBBBN','BNBNNNN','BNNNBNN','BNNBNNN','BBBNBNN']
B= ['BNBBNNN','BNNBBNN','BBNNBNN','BNBBBBN','BBNNNBN','BNNNBBN','BBBBNBN','BBNBBBN','BBBNBBN','BBNBNNN']
C= ['NNNBBNB','NNBBNNB','NNBNNBB','NBBBBNB','NBNNNBB','NBBNNNB','NBNBBBB','NBBBNBB','NBBNBBB','NNNBNBB']


#------------ création d'une palette gray red pour verifier que l'échantillonage des pixels est bon-------------

gray_red= ListedColormap(np.vstack([cm.gray(np.linspace(0, 1, 256)), [1, 0, 0, 1]]))

#---------------------------------------------------------------------------------------------------------------

def bw(img):
    # MODIF : conversion en float avant la somme (sinon débordement uint8 pour un JPEG)
    bw= (img[:,:, 0].astype(float)+img[:,:, 1].astype(float)+img[:,:, 2].astype(float))/3;
    return bw

img= bw(plt.imread("./EAN13.jpg"));
img2= bw(plt.imread("./ean_13.png"));
img3= bw(plt.imread("./image.png"));
img4= bw(plt.imread("./image4.jpg"))

#M1# (optionnel) les PNG sont lus par plt.imread en float dans [0,1] alors que les JPEG sont en [0,255] :
# on ramène tout dans [0,255] pour que l'histogramme d'Otsu (range=(0,256)) soit valide
def vers_255(im):
    return im*255 if im.max() <= 1.0 else im
img= vers_255(img)
img2= vers_255(img2)
img3= vers_255(img3)
img4= vers_255(img4)
#M1#


# img = mpimg.bw


def rayon_manuel(img):
    plt.imshow(img)
    print("Click 2 points on the image...")
    points = plt.ginput(2)

    plt.close() 
    return points

# MODIF : L peut être imposé de l'extérieur, et les indices sont bornés à l'image
def signature(x1,y1,x2,y2,img,visualisation,L=None):
        if L is None:
            L= int(np.ceil(np.sqrt((x2-x1)**2+(y2-y1)**2)))
        
        t= np.linspace(0,1,L)
        xk= x1 + t * (x2 - x1)
        yk= y1 + t * (y2 - y1)
        
        if visualisation==True:
            # visualsation --------------------------------------------------------
            rayonne= img.copy()
            rayonne[np.round(yk).astype(int),np.round(xk).astype(int)]= img.max() +1        
            plt.figure()
            plt.imshow(rayonne, cmap= gray_red)
            plt.title('visualisation des pixels traversés (en rouge)')
            plt.plot()
            #----------------------------------------------------------------------
        
        #methode plus proche voisin: pixel=[ligne(y), colonne(x)]
        ik= np.clip(np.round(yk).astype(int), 0, img.shape[0]-1)
        jk= np.clip(np.round(xk).astype(int), 0, img.shape[1]-1)
        
        pixels_code=img[ik,jk]     #  l' extraction des pixels coupés par le rayon 
        return L, pixels_code

# MODIF : retourne aussi le profil binaire (blanc = 1, noir = 0, comme l'annexe)
def binariser(pixels_code,seuil,Final=False):
    profil_binaire = (pixels_code > seuil).astype(int)
    indices_noires= np.where(profil_binaire == 0)[0]
    nb_barres = np.sum(np.diff(profil_binaire) == 1) #détecter les transitions noir → blanc
    if(profil_binaire[-1]==0):nb_barres+=1 #si le rayon fini par pixel noir alors pas de transition
    if Final==True    :
        print('taille du profil= '+str(len(profil_binaire)))
        print('nombre de barres= '+ str(nb_barres))
    return profil_binaire, indices_noires

def debut_fin_code(x1,y1,x2,y2,L,indices_noires):
    debut= indices_noires[0]
    fin= indices_noires[-1]
    xdebut= x1 + (debut/(L-1))*(x2-x1)
    ydebut= y1 + (debut/(L-1))*(y2-y1)
    xfin= x1 + (fin/(L-1))*(x2-x1)
    yfin= y1 + (fin/(L-1))*(y2-y1)
    return xdebut,ydebut,debut,xfin,yfin,fin

# MODIF : rayons=None pour ne plus cliquer à l'import du fichier
def lecture(img, rayons= None):
    if rayons is None:
        rayons= [rayon_manuel(img)]
    
    for rayon in rayons:
        
        x1,y1= rayon[0]
        x2,y2= rayon[1]
        
        
        L, pixels_code= signature(x1,y1,x2,y2,img,False)
        if L<95:
            print("le rayon de num°"+str(rayons.index(rayon)+1)+" n'est pas suffisant")
            continue
        N=256
        h, _ = np.histogram(pixels_code, bins=N, range=(0, 256))
        
        # Dénominateur commun : somme de 0 à N-1 de h(i) (vaut len(profil))
        total_pixels = np.sum(h)
        
        # 3. Calcul de w(k) et mu(k) pour k allant de 0 à 255
        i = np.arange(N)
        w = np.cumsum(h) / total_pixels
        mu = np.cumsum(i * h) / total_pixels
        # Moyenne totale mu(N - 1)
        mu_total = mu[-1]
        # 4. Calcul du critère crit(k)
        crit = w * (mu_total - mu)**2 + (1 - w) * (mu**2)
        seuil_otsu = np.argmax(crit)
        
        print('seuil de Otsu= '+ str(seuil_otsu))
        
        # MODIF : courbe du critère d'Otsu --------------------------------
        plt.figure(figsize=(8, 3))
        plt.plot(i, crit)
        plt.axvline(seuil_otsu, color='r', linestyle='--', label='seuil = '+str(seuil_otsu))
        plt.xlabel('k')
        plt.ylabel('crit(k)')
        plt.title("Critère d'Otsu")
        plt.grid(True)
        plt.legend()
        plt.show()
        #------------------------------------------------------------------

        
        
        profil_binaire, indices_noires= binariser(pixels_code,seuil_otsu)
        #M2# rayon sans aucun pixel noir : rien à décoder (sinon IndexError dans debut_fin_code)
        if len(indices_noires)==0:
            print("rayon rejeté : aucun pixel noir sur le rayon")
            continue
        #M2#
        xdebut,ydebut,debut,xfin,yfin,fin= debut_fin_code(x1,y1,x2,y2,L,indices_noires)
        
        # MODIF : u entier calculé AVANT la 2ème extraction, puis L_finale = 95*u
        longueur_utile= np.sqrt((xfin-xdebut)**2+(yfin-ydebut)**2)
        #M3# condition L=95u>=95 : la partie utile doit faire au moins 95 pixels (>= 1 échantillon par unité de base)
        if longueur_utile < 95:
            print("rayon rejeté : longueur utile = "+str(round(longueur_utile,1))+" px < 95, information insuffisante")
            continue
        #M3#
        u= max(1, int(round(longueur_utile/95)))
        L_finale= 95*u
        print('longueur du rayon utile= '+str(longueur_utile))
        print('u= '+ str(u))
        print('L_finale= '+str(L_finale))
        
        # MODIF : 2ème signature avec L imposé, binarisée avec le MÊME seuil
        L_finale, pixels_code_finales= signature(xdebut,ydebut,xfin,yfin,img,True,L_finale)
        profil_cb, indices_noires_2= binariser(pixels_code_finales,seuil_otsu,True)
        
        # vérification : le 1er et le dernier noir doivent être proches de 0 et L_finale-1
        print('1er noir= '+str(indices_noires_2[0])+' ; dernier noir= '+str(indices_noires_2[-1])+' ; L_finale-1= '+str(L_finale-1))
        
        plt.figure(figsize=(12, 3))
        plt.plot(profil_cb)
        plt.grid(True)
        plt.title('Signature binaire utile (blanc=1, noir=0)')
        plt.show()
    
    #M4# si tous les rayons ont été rejetés, profil_cb n'existe pas : on renvoie (None, None)
    if 'profil_cb' not in locals():
        return None, None
    #M4#
    #on retourne le profil binaire et u pour le décodage
    return profil_cb, u

#M5# ---------------- décodage EAN13 ----------------
GARDE_NORMALE= 'NBN'
GARDE_CENTRALE= 'BNBNB'
# annexe A.3 : famille des 6 chiffres de gauche -> premier chiffre
PREMIER_CHIFFRE= {'AAAAAA':0,'AABABB':1,'AABBAB':2,'AABBBA':3,'ABAABB':4,
                  'ABBAAB':5,'ABBBAA':6,'ABABAB':7,'ABABBA':8,'ABBABA':9}
# motif de 7 unités -> (famille, chiffre) ; moitié gauche : A ou B, moitié droite : C
TABLE_GAUCHE= {}
TABLE_DROITE= {}
for chiffre in range(10):
    TABLE_GAUCHE[A[chiffre]]= ('A',chiffre)
    TABLE_GAUCHE[B[chiffre]]= ('B',chiffre)
    TABLE_DROITE[C[chiffre]]= ('C',chiffre)

def profil_vers_unites(profil,u):
    # vote majoritaire sur chaque groupe de u échantillons -> 95 unités 'B'/'N'
    profil= np.asarray(profil)
    if len(profil)!=95*u:
        return None
    moyennes= profil.reshape(95,u).mean(axis=1)
    return "".join('B' if m>0.5 else 'N' for m in moyennes)

def cle_controle_ok(d):
    # annexe A.4 : (somme rangs impairs + 3*somme rangs pairs + chiffre 13) multiple de 10
    s= sum(d[0:12:2]) + 3*sum(d[1:12:2])
    print("cle de controle="+str(10%s))
    return (10 - s%10)%10 == d[12]

def decoder_sens(profil,u):
    # retourne (resultat, raison_echec, mesures) ; resultat=None si le sens testé n'est pas valide
    unites= profil_vers_unites(profil,u)
    if unites is None:
        return None, "longueur du profil != 95u", []
    if unites[0:3]!=GARDE_NORMALE or unites[45:50]!=GARDE_CENTRALE or unites[92:95]!=GARDE_NORMALE:
        return None, "gardes incorrectes : "+unites[0:3]+" / "+unites[45:50]+" / "+unites[92:95], []
    familles= ""
    chiffres= []
    mesures= []
    for k in range(12):
        debut= 3+7*k if k<6 else 50+7*(k-6)
        motif= unites[debut:debut+7]
        table= TABLE_GAUCHE if k<6 else TABLE_DROITE
        if motif not in table:
            return None, "motif "+motif+" (chiffre de rang "+str(k+2)+") absent des tables", mesures
        famille, chiffre= table[motif]
        # mesure de ressemblance c(s_th,s_p) au niveau des échantillons (annexe C.2)
        s_th= np.repeat([1 if x=='B' else 0 for x in motif], u)
        s_p= np.asarray(profil[debut*u:(debut+7)*u])
        mesures.append(int(np.sum(s_th!=s_p)))
        if k<6:
            familles+= famille
        chiffres.append(chiffre)
    if familles not in PREMIER_CHIFFRE:
        return None, "suite de familles "+familles+" absente de la table du 1er chiffre", mesures
    code= [PREMIER_CHIFFRE[familles]]+chiffres
    if not cle_controle_ok(code):
        return None, "clé de contrôle fausse pour "+"".join(map(str,code)), mesures
    return "".join(map(str,code)), "", mesures

def decoder_deux_sens(profil,u):
    # essaie le sens normal puis le sens inversé ; None => rayon rejeté (nouveau tirage nécessaire)
    if profil is None or u is None:
        print("aucun profil exploitable : rayon rejeté")
        return None
    for nom,p in (("normal",profil),("inversé",profil[::-1])):
        code, raison, mesures= decoder_sens(p,u)
        if code is not None:
            print("code décodé (sens "+nom+") = "+code+" : clé de contrôle OK")
            print("mesures de ressemblance c(s_th,s_p) par chiffre = "+str(mesures)+" (sur "+str(7*u)+" échantillons)")
            return code
        print("sens "+nom+" refusé : "+raison)
    print("rayon rejeté : aucun des deux sens n'est valide")
    return None
#M5#

# profil, u= lecture(img)
# profil, u= lecture(img2)
# profil, u= lecture(img3)
profil, u= lecture(img4)

def decoder(profil,u,flag=0):
    #blanc = 1, noir = 0
    if flag==1:
        print("vous avez deja essayer les deux senses")
        return False
    profil_reduit= [np.round(sum(profil[i:i+u]) / u).astype(int) for i in range(0,len(profil),u)]
    for indice in range(len(profil_reduit)):
        if profil_reduit[indice]==1:
            profil_reduit[indice]='B'
        else:
            profil_reduit[indice]='N'
    code=["".join(profil_reduit[i:i+7]) for i in range(0, len(profil_reduit), 7)]
    code=["A" if x in A else "B" if x in B else "C" if x in C else x for x in code]
    if bool(set(code) - {"A", "B", "C"}):
        return decoder(profil[::-1],u,)
    return code
    
    print(code)
    # return code
    
#M6# appel du nouveau décodeur (ne doit pas dépasser un millième de seconde)
t0= time.perf_counter()
resultat= decoder_deux_sens(profil,u)
print("temps de décodage= "+str(round(1000*(time.perf_counter()-t0),3))+" ms")
#M6#

#ne doit pas depasser un millieme de seconde
#decoder(profil,u)   # M6 : ligne mise en commentaire (l'ancien decoder() ne passe jamais flag=1 -> récursion infinie)

print(f"Finished in {time.time() - start_time:.2f} seconds")



    