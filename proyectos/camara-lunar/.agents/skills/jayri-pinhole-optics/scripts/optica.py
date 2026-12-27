"""Óptica del estenopo de Jayri. Lee las cotas de jayri/p6/p6.py. Ejecutar con --help para variarlas."""
import argparse
import ast
import json
from math import atan, cos, degrees, hypot, log2, sqrt
from pathlib import Path

P6 = Path(__file__).resolve().parents[4]/'jayri'/'p6'/'p6.py'


def cotas():
    """Las constantes de p6.py, sin importarlo: así no hace falta CadQuery para una cuenta."""
    c = {}
    for n in ast.parse(P6.read_text()).body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name):
            try:
                c[n.targets[0].id] = eval(compile(ast.Expression(n.value), str(P6), 'eval'), {'dict': dict, 'sum': sum}, c)
            except NameError:
                pass
    return c


p = cotas()
BOCA_Z, BOCA_RADIO, GARGANTA_RADIO = p['ESTENOPO_Z']-p['BOCA']['z'], p['BOCA']['r'], p['BOCA']['r_garganta']
GARGANTA_Z = p['ESTENOPO_Z']-p['LAMINA_Z'][0]


def medir(h, distancia, diametro, onda_nm):
    if not 0 <= h <= p['CARRERA'] or min(distancia, diametro, onda_nm) <= 0:
        raise ValueError('Revisar recorrido 0…10 y parámetros ópticos positivos.')
    x, y = (v/2 for v in p['AREA'])
    esquina = hypot(x, y+h)
    cos4 = cos(atan(esquina/distancia))**4
    # Holgura del haz extremo en la boca y en la garganta de la bocina, incluida la semiabertura.
    margen = min(BOCA_RADIO-diametro/2-BOCA_Z*esquina/distancia,
                 GARGANTA_RADIO-diametro/2-GARGANTA_Z*esquina/distancia)
    return {k: round(v,4) for k,v in {
        'elevacion_y_mm':h,'distancia_z_mm':distancia,'estenopo_mm':diametro,
        'diametro_mielenz_mm':1.844*sqrt(onda_nm*1e-6*distancia),'numero_f':distancia/diametro,
        'vertical_inferior_grados':degrees(atan((h-y)/distancia)),
        'vertical_superior_grados':degrees(atan((h+y)/distancia)),
        'angulo_centro_grados':degrees(atan(h/distancia)),
        'horizontal_centrado_grados':2*degrees(atan(x/distancia)),
        'circulo_requerido_mm':2*esquina,'iluminacion_relativa_esquina':cos4,
        'perdida_esquina_EV':-log2(cos4),'margen_radial_minimo_bocina_mm':margen,
    }.items()}


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--altura',nargs='+',type=float,default=[0,5,p['CARRERA']])
    parser.add_argument('--distancia',type=float,default=p['DISTANCIA'])
    parser.add_argument('--diametro',type=float,default=p['ESTENOPO'])
    parser.add_argument('--onda-nm',type=float,default=450)
    a = parser.parse_args()
    try:
        print(json.dumps([medir(h,a.distancia,a.diametro,a.onda_nm) for h in a.altura],indent=2))
    except ValueError as error:
        parser.error(str(error))
