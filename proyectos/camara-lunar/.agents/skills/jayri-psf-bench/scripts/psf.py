"""PSF en un plano CFA, sin demosaico. Un punto luminoso (centro o esquina) por serie."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import label


def leer(ruta, roi, fase):
    import rawpy
    x,y,w,h = roi
    fy,fx = fase
    with rawpy.imread(str(ruta)) as raw:
        mosaico = raw.raw_image_visible
        if min(x,y)<0 or min(w,h)<16 or x+w>mosaico.shape[1] or y+h>mosaico.shape[0]:
            raise ValueError('ROI fuera del RAW o demasiado pequeña.')
        if any(v%2 for v in roi) or raw.raw_pattern is None or raw.raw_pattern.shape!=(2,2):
            raise ValueError('Se requiere CFA Bayer 2 × 2 y ROI de coordenadas y tamaños pares.')
        fase_roi = np.s_[y+fy:y+h:2,x+fx:x+w:2]
        canal = int(raw.raw_colors_visible[y+fy,x+fx])
        techo = raw.camera_white_level_per_channel
        blanco = (techo[canal] if techo and techo[canal] else raw.white_level)
        muestras = mosaico[fase_roi].astype(float)
        marca = (mosaico.shape,raw.color_desc,tuple(raw.raw_pattern.flat),canal,blanco)
        return muestras, marca, bool(np.any(muestras >= blanco))


def normalizar(imagen):
    suma = imagen.sum()
    if not np.isfinite(suma) or suma<=0:
        raise ValueError('Sin energía medible en la ROI.')
    return imagen/suma


def metricas(energia, paso):
    yy,xx = np.indices(energia.shape)
    cx,cy = (energia*xx).sum(),(energia*yy).sum()
    r = np.hypot(xx-cx,yy-cy)
    orden = np.argsort(r,axis=None)
    f = np.cumsum(energia.ravel()[orden])
    media = energia >= energia.max()/2
    componentes,_ = label(media)
    pico = np.unravel_index(energia.argmax(),energia.shape)
    yp,xp = np.where(componentes == componentes[pico])
    cov = np.cov(np.stack((xx.ravel(),yy.ravel())),aweights=energia.ravel(),ddof=0)
    ejes = np.maximum(np.linalg.eigvalsh(cov),0)
    return {'centroide_xy_px_plano':[float(cx),float(cy)],
            'ancho_xy_lobulo_a_media_altura_um':[float((np.ptp(xp)+1)*paso),float((np.ptp(yp)+1)*paso)],
            'r50_um':float(r.ravel()[orden[np.searchsorted(f,.5)]]*paso),
            'r80_um':float(r.ravel()[orden[np.searchsorted(f,.8)]]*paso),
            'relacion_ejes_rms':float(np.sqrt(ejes[1]/ejes[0])) if ejes[0]>0 else None}


def teoria(ruta, forma, paso_um, distancia_mm, onda_nm):
    # Difracción escalar de Fresnel de los agujeros, con iluminación plana monocromática.
    # Muestreo 2x del plano CFA, relleno a ambos lados para limitar el retorno periódico.
    from scipy.fft import fft2, ifft2, fftfreq
    datos = np.loadtxt(ruta,delimiter=',',ndmin=2)
    if datos.shape[1]!=3 or not np.all(np.isfinite(datos)) or np.any(datos[:,2]<=0):
        raise ValueError('CSV sin encabezado de x_mm,y_mm,diametro_mm.')
    alto,ancho = forma
    dy = paso_um/2
    ny,nx = 4*alto,4*ancho
    v,u = np.ogrid[:ny,:nx]
    u,v = (u-(nx-1)/2)*dy,(v-(ny-1)/2)*dy
    mascara = np.zeros((ny,nx),bool)
    for x,y,d in datos*1000:
        if abs(x)+d/2 >= ancho*paso_um/2 or abs(y)+d/2 >= alto*paso_um/2:
            raise ValueError('La máscara nominal excede el campo. Ampliar la ROI.')
        mascara |= ((u-x)**2+(v-y)**2 <= (d/2)**2)
    f2 = fftfreq(ny,dy)[:,None]**2+fftfreq(nx,dy)[None,:]**2
    propagado = ifft2(fft2(mascara)*np.exp(-1j*np.pi*(onda_nm/1000)*(distancia_mm*1000)*f2))
    centro = np.abs(propagado[alto:3*alto,ancho:3*ancho])**2
    return normalizar(centro.reshape(alto,2,ancho,2).mean(axis=(1,3)))


def ejecutar(a):
    if min(a.pixel_um,a.onda_nm,a.distancia_mm)<=0:
        raise ValueError('Paso, longitud de onda y distancia deben ser positivos.')
    sumas = []
    firma = None
    for rutas in (a.punto,a.oscuro):
        total = None
        for ruta in rutas:
            imagen,marca,saturada = leer(ruta,a.roi,a.fase)
            if firma is not None and marca!=firma:
                raise ValueError('Los RAW tienen sensores, fases o niveles diferentes.')
            if saturada:
                raise ValueError(f'ROI saturada en {ruta}. Reducir exposición.')
            firma = marca
            total = imagen if total is None else total+imagen
        sumas.append(total/len(rutas))
    diferencia = sumas[0]-sumas[1]
    borde = np.r_[diferencia[0],diferencia[-1],diferencia[1:-1,0],diferencia[1:-1,-1]]
    fondo = np.median(borde)
    sigma = 1.4826*np.median(np.abs(borde-fondo))
    energia = np.where(diferencia>fondo+3*sigma,diferencia-fondo,0)
    if energia.max()<=0 or energia.max()<6*sigma:
        raise ValueError('El punto no se distingue del fondo de la ROI.')
    psf = normalizar(energia)
    paso = 2*a.pixel_um
    medidas = metricas(psf,paso)
    campos = {'psf':psf}
    if a.mascara:
        ideal = teoria(a.mascara,psf.shape,paso,a.distancia_mm,a.onda_nm)
        medidas['teoria'] = metricas(ideal,paso)
        medidas['distancia_variacion_total_sin_registrar'] = float(np.abs(ideal-psf).sum()/2)
        campos['teoria'] = ideal
    datos = vars(a).copy()
    datos['resultados'] = medidas
    datos['sigma_fondo_dn'] = float(sigma)
    datos['paso_plano_um'] = paso
    np.savez_compressed(str(a.salida)+'.npz',**campos)
    Path(str(a.salida)+'.json').write_text(json.dumps(datos,indent=2,ensure_ascii=False)+'\n')
    return medidas


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--punto',nargs='+',required=True)
    p.add_argument('--oscuro',nargs='+',required=True)
    p.add_argument('--roi',type=int,nargs=4,required=True,metavar=('X','Y','ANCHO','ALTO'))
    p.add_argument('--fase',type=int,choices=(0,1),nargs=2,default=(0,0),metavar=('FILA','COLUMNA'))
    p.add_argument('--pixel-um',type=float,required=True)
    p.add_argument('--distancia-mm',type=float,default=2)
    p.add_argument('--onda-nm',type=float,default=550)
    p.add_argument('--mascara',help='CSV nominal x,y,diámetro en mm, ejes de imagen, centro de ROI como origen.')
    p.add_argument('--salida',required=True,help='Prefijo para métricas JSON y matrices NPZ.')
    try:
        print(json.dumps(ejecutar(p.parse_args()),indent=2))
    except (ValueError,OSError) as error:
        p.error(str(error))
