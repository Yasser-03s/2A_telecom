import time; start_time = time.time()
import random as rand

import matplotlib.pyplot as plt
import numpy as np

from collections import Counter
compteur_codes = Counter()

from matplotlib import cm
from matplotlib.colors import ListedColormap

#------------ création d'une palette gray red pour verifier que l'échantillonage des pixels est bon-------------

gray_red= ListedColormap(np.vstack([cm.gray(np.linspace(0, 1, 256)), [1, 0, 0, 1]]))

#---------------------------------------------------------------------------------------------------------------

A = ['BBBNNBN', 'BBNNBBN', 'BBNBBNN', 'BNNNNBN', 'BNBBBNN',
     'BNNBBBN', 'BNBNNNN', 'BNNNBNN', 'BNNBNNN', 'BBBNBNN']
B = ['BNBBNNN', 'BNNBBNN', 'BBNNBNN', 'BNBBBBN', 'BBNNNBN',
     'BNNNBBN', 'BBBBNBN', 'BBNBBBN', 'BBBNBBN', 'BBNBNNN']
C = ['NNNBBNB', 'NNBBNNB', 'NNBNNBB', 'NBBBBNB', 'NBNNNBB',
     'NBBNNNB', 'NBNBBBB', 'NBBBNBB', 'NBBNBBB', 'NNNBNBB']

GARDE_NORMALE = 'NBN'
GARDE_CENTRALE = 'BNBNB'

PREMIER_CHIFFRE = {
    'AAAAAA': 0, 'AABABB': 1, 'AABBAB': 2, 'AABBBA': 3,
    'ABAABB': 4, 'ABBAAB': 5, 'ABBBAA': 6, 'ABABAB': 7,
    'ABABBA': 8, 'ABBABA': 9
}

TABLE_GAUCHE = {}
TABLE_DROITE = {}
for chiffre in range(10):
    TABLE_GAUCHE[A[chiffre]] = ('A', chiffre)
    TABLE_GAUCHE[B[chiffre]] = ('B', chiffre)
    TABLE_DROITE[C[chiffre]] = ('C', chiffre)


def bw(img):
    """Convertit une image RGB en niveaux de gris."""
    return (img[:, :, 0].astype(float)
            + img[:, :, 1].astype(float)
            + img[:, :, 2].astype(float)) / 3


def vers_255(im):
    """Ramène les images PNG [0, 1] et JPEG [0, 255] sur la même échelle."""
    return im * 255 if im.max() <= 1.0 else im


def signature(x1, y1, x2, y2, img, longueur=None):
    if longueur is None:
        longueur = int(np.ceil(np.hypot(x2 - x1, y2 - y1)))

    t = np.linspace(0, 1, longueur)
    xk = x1 + t * (x2 - x1)
    yk = y1 + t * (y2 - y1)

    ik = np.clip(np.round(yk).astype(int), 0, img.shape[0] - 1)
    jk = np.clip(np.round(xk).astype(int), 0, img.shape[1] - 1)
    return longueur, img[ik, jk]


def binariser(pixels_code, seuil):
    profil_binaire = (pixels_code > seuil).astype(int)
    indices_noires = np.where(profil_binaire == 0)[0]
    return profil_binaire, indices_noires


def debut_fin_code(x1, y1, x2, y2, longueur, indices_noires):
    debut = indices_noires[0]
    fin = indices_noires[-1]
    xdebut = x1 + (debut / (longueur - 1)) * (x2 - x1)
    ydebut = y1 + (debut / (longueur - 1)) * (y2 - y1)
    xfin = x1 + (fin / (longueur - 1)) * (x2 - x1)
    yfin = y1 + (fin / (longueur - 1)) * (y2 - y1)
    return xdebut, ydebut, xfin, yfin


def lecture_rayon(img, rayon):
    """Extrait et binarise la zone utile d'un rayon. Retourne (profil, u) ou None."""
    (x1, y1), (x2, y2) = rayon

    longueur, pixels_code = signature(x1, y1, x2, y2, img)
    if longueur < 95:
        return None

    histogramme, _ = np.histogram(
        pixels_code, bins=256, range=(0, 256)
    )
    total_pixels = np.sum(histogramme)
    if total_pixels == 0:
        return None

    i = np.arange(256)
    w = np.cumsum(histogramme) / total_pixels
    mu = np.cumsum(i * histogramme) / total_pixels
    mu_total = mu[-1]
    critere = w * (mu_total - mu) ** 2 + (1 - w) * mu ** 2
    seuil_otsu = int(np.argmax(critere))

    _, indices_noires = binariser(pixels_code, seuil_otsu)
    if len(indices_noires) == 0:
        return None

    xdebut, ydebut, xfin, yfin = debut_fin_code(
        x1, y1, x2, y2, longueur, indices_noires
    )

    longueur_utile = np.hypot(xfin - xdebut, yfin - ydebut)
    if longueur_utile < 95:
        return None

    u = max(1, int(round(longueur_utile / 95)))
    longueur_finale = 95 * u
    _, pixels_finales = signature(
        xdebut, ydebut, xfin, yfin, img, longueur_finale
    )
    profil, indices_noires_finales = binariser(pixels_finales, seuil_otsu)

    if len(indices_noires_finales) == 0:
        return None

    return profil, u


def profil_vers_unites(profil, u):
    profil = np.asarray(profil)
    if len(profil) != 95 * u:
        return None
    moyennes = profil.reshape(95, u).mean(axis=1)
    return ''.join('B' if moyenne > 0.5 else 'N' for moyenne in moyennes)


def cle_controle_ok(chiffres):
    somme = sum(chiffres[0:12:2]) + 3 * sum(chiffres[1:12:2])

    return (10 - somme % 10) % 10 == chiffres[12]


def decoder_sens(profil, u):
    unites = profil_vers_unites(profil, u)
    if unites is None:
        return None

    if (unites[0:3] != GARDE_NORMALE
            or unites[45:50] != GARDE_CENTRALE
            or unites[92:95] != GARDE_NORMALE):
        return None

    familles = ''
    chiffres = []

    for k in range(12):
        debut = 3 + 7 * k if k < 6 else 50 + 7 * (k - 6)
        motif = unites[debut:debut + 7]
        table = TABLE_GAUCHE if k < 6 else TABLE_DROITE

        if motif not in table:
            return None

        famille, chiffre = table[motif]
        if k < 6:
            familles += famille
        chiffres.append(chiffre)

    if familles not in PREMIER_CHIFFRE:
        return None

    code = [PREMIER_CHIFFRE[familles]] + chiffres
    if not cle_controle_ok(code):
        return None

    return ''.join(map(str, code))


def decoder_deux_sens(profil, u):
    if profil is None or u is None:
        return None

    code = decoder_sens(profil, u)
    if code is not None:
        return code

    return decoder_sens(profil[::-1], u)


def rayon_aleatoire(img, n):
    hauteur, largeur = img.shape
    rayons = []
    for _ in range(n):
        point_gauche = (0, rand.randint(0, hauteur - 1))
        point_droit = (largeur - 1, rand.randint(0, hauteur - 1))
        rayons.append([point_gauche, point_droit])
    return rayons


def visualiser(img,rayons):
    
    for rayon in rayons:
        x1,y1= rayon[0]
        x2,y2= rayon[1]
        L= int(np.ceil(np.sqrt((x2-x1)**2+(y2-y1)**2)))
        
        t= np.linspace(0,1,L)
        xk= x1 + t * (x2 - x1)
        yk= y1 + t * (y2 - y1)
        # visualsation --------------------------------------------------------
        rayonne= img.copy()
        rayonne[np.round(yk).astype(int),np.round(xk).astype(int)]= img.max() +1        
        plt.figure()
        plt.imshow(rayonne, cmap= gray_red)
        plt.title('visualisation des pixels traversés (en rouge)')
        plt.plot()
        #----------------------------------------------------------------------

def nonsupervise(img, n, verif=False):
    """
    verif=False : arrête au premier rayon décodable.
    verif=True  : teste les n rayons.

    Retourne le code décodé, ou None si aucun rayon n'est valide.
    """
    if n < 1:
        raise ValueError("n doit être supérieur ou égal à 1")

    rayons = rayon_aleatoire(img, n)
    nombre_valides = 0
    code_final = None

    for rayon in rayons:
        resultat = lecture_rayon(img, rayon)
        if resultat is None:
            continue

        profil, u = resultat
        code = decoder_deux_sens(profil, u)
        if code is None:
            continue
        compteur_codes[code] += 1
        nombre_valides += 1
        if code_final is None:
            code_final = code

        if not verif:
            break

    if verif:
        print(f"{nombre_valides}/{n}")
    for code, nb in compteur_codes.most_common():
        print(f"{nb} : {code}")

    return code_final


image = bw(plt.imread("./image4.jpg"))
image = vers_255(image)

nonsupervise(image, n=1000, verif=True)

print(f"Finished in {time.time() - start_time:.2f} seconds")
