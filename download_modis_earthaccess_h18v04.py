#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Description
-----------
Script used for downloading the modis files for the products MOD11A1 and MOD09GQ 
over a time period using EARTHACCESS (remplace pymodis obsolète).

Example
-------
python download_modis_images_earthaccess.py --username nawalchahboune --password NawalFrance2026@ --start_date 2017-01-01 --stop_date 2017-01-31 --n_threads 8

Else
----
"""

import earthaccess
import os 
import utils as us

from argparse import ArgumentParser
import pandas
from datetime import timedelta, datetime
import pymp


def get_hdf(username: str,
            password: str, 
            tiles: str, 
            start: str, 
            stop: str, 
            short_name: str, 
            n_threads: int):
    """
    Description
    -----------
    Downloading the data (hdf, xml) at tile for the instrument short_name at 
    time period [start, stop] using EARTHACCESS.
    
    Parameters
    ----------
    username: string
        Username to connect to NASA EarthData.
    password: string
        Password to connect to NASA EarthData.
    tiles: string
        Identifier of a tile. Format: "hHHvVV" with: HH: 00->35 and VV: 00->17.
    start: string
        Starting date. Format: "YYYY-MM-DD".
    stop: string
        Ending date. Format: "YYYY-MM-DD".
    short_name: string
        Shortened name referencing a product used in modis. For example: MOD11A1.061 
    n_threads: int
        Number of threads on which to parallelize the download.
    """
    
    # Making the tree structure. 
    path = os.path.join('data','hdf_files',short_name)
    os.makedirs(path, exist_ok=True)
    
    # Configuration earthaccess
    os.environ['EARTHDATA_USERNAME'] = username
    os.environ['EARTHDATA_PASSWORD'] = password
    
    # Getting the dates for the time period and splitting it into n_threads chunks for adequate multi-threading.
    l_days = [t.strftime('%Y-%m-%d') for t in list(pandas.date_range(datetime.strptime(start, '%Y-%m-%d'),datetime.strptime(stop, '%Y-%m-%d')-timedelta(days=0),freq='d'))]
    
    # Need to split the work as much as possible. l_days is the limit at which 
    # it wouldn't be possible to fully parallelize the work
    if n_threads >= len(l_days):
        n_threads = len(l_days) 
    
    # Processing the dates to split them into n_threads chunk for parallelization.
    l_days1 = us.date_into_n_chunk(l_days, n_threads)
    
    # Parallelizing using pymp
    with pymp.Parallel(n_threads) as p:
        for split in p.range(0,n_threads):
            start_chunk = l_days1[split][0]
            stop_chunk = l_days1[split][1]
            try: 
                print("Downloading for day {} to day {}".format(start_chunk, stop_chunk))
                
                # Authentification earthaccess
                auth = earthaccess.login()
                if not auth:
                    print(f"❌ Échec authentification pour chunk {split}")
                    continue
                
                # Recherche des données avec earthaccess
                product_short = short_name.split('.')[0]  # MOD21A1D.061 -> MOD21A1D
                
                results = earthaccess.search_data(
                    short_name=product_short,
                    version='061',
                    temporal=(start_chunk, stop_chunk),
                    granule_name=f"*.{tiles}.*"
                )
                
                if results:
                    print(f"  Trouvé {len(results)} fichiers {tiles} pour {product_short}")
                    # Téléchargement avec earthaccess
                    files = earthaccess.download(results, path)
                    print(f"  ✅ Téléchargé {len(files)} fichiers")
                else:
                    print(f"  ⚠️ Aucun fichier {tiles} trouvé pour {product_short}")
                    
            except Exception as e:
                print("Download Error, the data from tiles {} at date {} -> {} can't be downloaded: {}".format(tiles, start_chunk, stop_chunk, e))
        
        
if __name__ == "__main__":
    parser = ArgumentParser()
    # username and password should be removed if ever put somewhere online
    parser.add_argument('--username', type=str, default="nawalchahboune")
    parser.add_argument('--password', type=str, default="NawalFrance2026@")
    parser.add_argument('--start_date', type=str, default="2017-01-01")
    parser.add_argument('--stop_date', type=str, default="2017-01-31")  # Période plus courte par défaut
    parser.add_argument('--n_threads', type=int, default=4)  # Moins de threads par défaut
    
    args = parser.parse_args()
    
    # Parameters
    user = args.username
    passw = args.password
    debut = args.start_date
    fin = args.stop_date
    n_threads = args.n_threads
    
    # Products names (MÊMES que l'original)
    short_names = ["MOD21A1D.061", "MOD09GQ.061"]  # SEULEMENT les 2 essentiels
    # Note: MOD44W.061 = 1 file/year so super fast to download.
    # Much slower for MOD11A1.061 and MOD21A1D.061
    # And even more slow for MOD09GQ.061 and MOD09GA.061
    # If you want the minimal working data, only download MOD21A1D.061 and 
    # MOD09GQ.061
    # !!! I also download MOD09GA RGB but don't process those later.
    
    # Tile of interest (MÊME que l'original)
    tiles = "h18v04" # centered on France, Italy, Spain, Germany
    
    # The download of the data is parallelized to accelerate the process
    for name in short_names:
        print("Downloading the Data of {}".format(name))
        get_hdf(username = user, password = passw, tiles = tiles, start = debut, stop = fin, short_name = name, n_threads = n_threads)