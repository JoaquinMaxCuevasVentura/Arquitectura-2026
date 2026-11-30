"""Modelo geométrico del P1. Ejecutar con --help para variar el montaje."""
import argparse
import json
from math import atan, cos, degrees, hypot, log2, sqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4]/'jayri'/'prototipo'))
import parametros as p


def medir(h, distancia, diametro, onda_nm):
    if not 0 <= h <= p.RECORRIDO or min(distancia, diametro, onda_nm) <= 0:
        raise ValueError('Revisar recorrido 0…10 y parámetros ópticos positivos.')
    x, y = (v/2 for v in p.AREA)
    esquina = hypot(x, y+h)
    cos4 = cos(atan(esquina/distancia))**4
    # Radio del haz extremo en cada extremo del cono lineal, incluida la semia­bertura.
    margen = min(p.BOCA_RADIO-diametro/2-abs(p.BOCA_Z)*esquina/distancia,
                 p.GARGANTA_RADIO-diametro/2)
    return {k: round(v,4) for k,v in {
        'elevacion_y_mm':h,'distancia_z_mm':distancia,'estenopo_mm':diametro,
        'diametro_mielenz_mm':1.844*sqrt(onda_nm*1e-6*distancia),'numero_f':distancia/diametro,
        'vertical_inferior_grados':degrees(atan((h-y)/distancia)),
        'vertical_superior_grados':degrees(atan((h+y)/distancia)),
        'angulo_centro_grados':degrees(atan(h/distancia)),
        'horizontal_centrado_grados':2*degrees(atan(x/distancia)),
        'circulo_requerido_mm':2*esquina,'iluminacion_relativa_esquina':cos4,
        'perdida_esquina_EV':-log2(cos4),'margen_radial_minimo_crater_mm':margen,
    }.items()}


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--altura',nargs='+',type=float,default=[0,5,p.RECORRIDO])
    parser.add_argument('--distancia',type=float,default=p.PAPEL_Z)
    parser.add_argument('--diametro',type=float,default=p.ESTENOPO)
    parser.add_argument('--onda-nm',type=float,default=550)
    a = parser.parse_args()
    try:
        print(json.dumps([medir(h,a.distancia,a.diametro,a.onda_nm) for h in a.altura],indent=2))
    except ValueError as error:
        parser.error(str(error))
