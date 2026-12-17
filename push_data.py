from pymongo import MongoClient
import os
from dotenv import load_dotenv
import sys 
import json

load_dotenv()

mongo_uri = os.getenv("MONGO_URI")

import certifi
ca = certifi.where()

import pandas as pd
import numpy as np
from networksecurity.exception import NetworkSecurityException
from networksecurity.logger import logging


class NetworkDataExtract():
    def __init__(self):
        try:
            pass
        except Exception as e:
            raise NetworkSecurityException(e, sys)

    def csv_to_json_convertor(self, file_path):
        try:
            data = pd.read_csv(file_path)
            data = data.reset_index(drop=True)
            records = list(json.loads(data.T.to_json()).values())
            return records
    
        except Exception as e:
            raise NetworkSecurityException(e, sys)

    def insert_data_mongodb(self, records, db, collection):
        try:
            if not mongo_uri:
                raise ValueError("MONGO_URI environment variable is not set")
            self.db = db
            self.collection = collection
            self.records = records

            with MongoClient(mongo_uri, tlsCAFile=ca) as self.mongo_client:
                self.db = self.mongo_client[self.db]
                self.collection = self.db[self.collection]
                self.collection.insert_many(self.records)
            return(len(self.records))

        except Exception as e:
            raise NetworkSecurityException(e, sys)

if __name__ == '__main__':
    FILE_PATH = "Network_Data/phisingData.csv"
    DB = "DB"
    Collection = "NetworkData"
    networkobj = NetworkDataExtract()
    records = networkobj.csv_to_json_convertor(file_path=FILE_PATH)
    no_of_records = networkobj.insert_data_mongodb(records, DB, Collection)
    print(no_of_records)