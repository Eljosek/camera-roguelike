"""
Script para descargar assets de itch.io
Usa wget o descarga manual si esto falla
"""

import os
import urllib.request
import zipfile
import shutil

# URLs de los packs (links directos a descargas)
ASSETS = {
    "platformer_character": {
        "url": "https://merakintsugi.itch.io/platformer-character-pack",
        "destination": "assets/player",
        "note": "Descarga manual: extrae en assets/player"
    },
    "tileset": {
        "url": "https://cainos.itch.io/pixel-art-top-down-basic",
        "destination": "assets/tiles",
        "note": "Descarga manual: extrae en assets/tiles"
    }
}

def download_assets():
    print("=" * 60)
    print("DESCARGADOR DE ASSETS - Camera Roguelike")
    print("=" * 60)
    print()
    print("INSTRUCCIONES DE DESCARGA MANUAL:")
    print()
    
    for name, info in ASSETS.items():
        print(f"  {name.upper()}")
        print(f"   URL: {info['url']}")
        print(f"   Destino: {info['destination']}")
        print(f"   Instruccion: {info['note']}")
        print()
    
    print("=" * 60)
    print("PASOS:")
    print("1. Ve a cada URL en tu navegador")
    print("2. Descarga el .zip")
    print("3. Extrae en la carpeta 'destination'")
    print("=" * 60)

if __name__ == "__main__":
    download_assets()
