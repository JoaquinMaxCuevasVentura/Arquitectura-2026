"""Ensayo reproducible de lectura RAW y rechazo de saturación. Requiere tifffile."""
from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import tifffile
from psf import ejecutar


def dng(ruta, imagen):
    matriz = tuple(v for i in range(9) for v in (int(i%4==0),1))
    etiquetas = [(50706,'B',4,(1,4,0,0),False),(50707,'B',4,(1,1,0,0),False),
                 (50708,'s',0,'Jayri DNG sintetico',False),(33421,'H',2,(2,2),False),
                 (33422,'B',4,(0,1,1,2),False),(50714,'H',1,100,False),
                 (50717,'I',1,16383,False),(50778,'H',1,21,False),(50721,'2i',9,matriz,False)]
    tifffile.imwrite(ruta,imagen.astype(np.uint16),photometric=32803,metadata=None,extratags=etiquetas)


with TemporaryDirectory() as carpeta:
    base = Path(carpeta)
    y,x = np.indices((128,128))
    negro = np.full((128,128),100)
    dng(base/'p.dng', negro + np.round(6000*np.exp(-((x-64)**2+(y-64)**2)/32)))
    dng(base/'d.dng', negro)
    dng(base/'s.dng', np.full_like(negro,16383))
    (base/'mascara.csv').write_text('0,0,0.05\n')
    config = Namespace(punto=[str(base/'p.dng')],oscuro=[str(base/'d.dng')],roi=[0,0,128,128],
                       fase=[0,0],pixel_um=1.55,distancia_mm=2,onda_nm=550,
                       mascara=str(base/'mascara.csv'),salida=str(base/'prueba'))
    m = ejecutar(config)
    assert np.allclose(m['centroide_xy_px_plano'],[32,32])
    assert np.isclose(m['relacion_ejes_rms'],1) and m['r80_um']>m['r50_um']
    with np.load(base/'prueba.npz') as a:
        assert np.isclose(a['psf'].sum(),1) and np.isclose(a['teoria'].sum(),1)
    config.punto = [str(base/'s.dng')]
    try:
        ejecutar(config)
    except ValueError as error:
        assert 'saturada' in str(error)
    else:
        raise AssertionError('El lector aceptó un punto saturado')
print('DNG sintético leído. Centro y simetría recuperados, energía normalizada y saturación rechazada.')
