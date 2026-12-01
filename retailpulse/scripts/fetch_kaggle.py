#!/usr/bin/env python3
"""Fetch original public Olist CSVs through KaggleHub, without checking in credentials.
For automated hosted builds, set KAGGLE_USERNAME / KAGGLE_KEY if Kaggle requires auth.
"""
import pathlib,shutil
from kagglehub import dataset_download
ROOT=pathlib.Path(__file__).resolve().parents[1]
raw=ROOT/'data'/'raw';raw.mkdir(parents=True,exist_ok=True)
path=pathlib.Path(dataset_download('olistbr/brazilian-ecommerce'))
needed=['olist_orders_dataset.csv','olist_order_items_dataset.csv','olist_customers_dataset.csv','olist_order_reviews_dataset.csv']
for file in needed:
 found=list(path.rglob(file))
 if not found:raise FileNotFoundError(f'Missing {file} in downloaded Kaggle archive at {path}')
 shutil.copy2(found[0],raw/file)
 print('Available',file,(raw/file).stat().st_size,'bytes')
