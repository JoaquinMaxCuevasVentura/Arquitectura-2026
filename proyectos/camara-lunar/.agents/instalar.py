"""Instala los módulos seleccionados únicamente en la carpeta de Jayri."""
import json
import os
import subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parent


def git(carpeta, *args):
    return subprocess.check_output(['git','-C',str(carpeta),*args],text=True).strip()


def instalar(repo, ficha):
    destino = BASE / 'fuentes' / repo
    destino.mkdir(parents=True, exist_ok=True)
    origen = 'https://github.com/'+repo.partition('@')[0]+'.git'
    if not (destino/'.git').is_dir():
        git(destino,'init','-q')
        git(destino,'remote','add','origin',origen)
    if git(destino,'remote','get-url','origin') != origen:
        raise ValueError(f'Origen diferente en {destino}')
    if git(destino,'status','--porcelain'):
        raise ValueError(f'La copia local tiene cambios en {destino}')
    referencia = ficha['commit']
    if subprocess.run(['git','-C',str(destino),'cat-file','-e',referencia],
                      stderr=subprocess.DEVNULL).returncode:
        git(destino,'fetch','--quiet','--filter=blob:none','--depth=1','origin',referencia)
    rutas = list(ficha['skills'].values()) + ficha['apoyo']
    if '.' not in rutas:
        git(destino,'sparse-checkout','set','--cone',*rutas)
    git(destino,'checkout','--quiet','--detach',referencia)
    for nombre, ruta in ficha['skills'].items():
        fuente = destino/ruta
        if not (fuente/'SKILL.md').is_file():
            raise ValueError(f'Falta {fuente}/SKILL.md')
        enlace = BASE/'skills'/nombre
        if enlace.is_symlink() and enlace.resolve() == fuente.resolve():
            continue
        if enlace.exists() or enlace.is_symlink():
            raise FileExistsError(enlace)
        enlace.symlink_to(os.path.relpath(fuente,enlace.parent),target_is_directory=True)
    print(f"{repo}  {referencia[:12]}  {len(ficha['skills'])} skills",flush=True)


if __name__ == '__main__':
    for proyecto, ficha in json.loads((BASE/'fuentes.json').read_text()).items():
        instalar(proyecto,ficha)
