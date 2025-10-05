#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de téléchargement MODIS avec earthaccess (moderne)
Remplace download_modis_images.py qui utilise pymodis obsolète
"""

import earthaccess
import os
from argparse import ArgumentParser
from datetime import datetime

def download_with_earthaccess(username, password, start_date, stop_date, n_threads=1):
    """Télécharge les données MODIS avec earthaccess"""
    
    # Configuration des credentials
    os.environ['EARTHDATA_USERNAME'] = username
    os.environ['EARTHDATA_PASSWORD'] = password
    
    # Authentification
    auth = earthaccess.login()
    if not auth:
        print("❌ Échec authentification")
        return
    
    print("✅ Authentification réussie!")
    
    # Produits à télécharger (mêmes que dans l'original)
    products = ["MOD11A1", "MOD09GQ", "MOD21A1D", "MOD09GA"]
    
    # Bounding box pour la France/Europe (approximatif de h18v04)
    bbox = (-10, 35, 20, 55)
    
    for product in products:
        print(f"\n📡 Téléchargement {product}...")
        
        # Création du dossier
        output_dir = f'data/hdf_files/{product}.061'
        os.makedirs(output_dir, exist_ok=True)
        
        try:
            # Recherche des données
            results = earthaccess.search_data(
                short_name=product,
                version='061',
                temporal=(start_date, stop_date),
                bounding_box=bbox
            )
            
            print(f"Trouvé {len(results)} fichiers pour {product}")
            
            if results:
                # Téléchargement (limitons à quelques fichiers pour test)
                files = earthaccess.download(results[:5], output_dir)
                print(f"✅ Téléchargé {len(files)} fichiers dans {output_dir}")
            else:
                print(f"⚠️ Aucun fichier trouvé pour {product}")
                
        except Exception as e:
            print(f"❌ Erreur pour {product}: {e}")

if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument('--username', type=str, required=True)
    parser.add_argument('--password', type=str, required=True)
    parser.add_argument('--start_date', type=str, default="2023-01-01")
    parser.add_argument('--stop_date', type=str, default="2023-01-03")
    parser.add_argument('--n_threads', type=int, default=1)
    
    args = parser.parse_args()
    
    download_with_earthaccess(
        args.username, 
        args.password, 
        args.start_date, 
        args.stop_date, 
        args.n_threads
    )