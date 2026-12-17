from networksecurity.exception import NetworkSecurityException
from networksecurity.logger import logging

from networksecurity.entity import DataIngestionConfig
from networksecurity.entity import DataIngestionArtifact
import os
import sys
import pymongo
from typing import List
from sklearn.model_selection import train_test_split
import pandas as pd
import numpy as np

from dotenv import load_dotenv
load_dotenv()

MONGO_DB_URL = os.getenv("MONGO_URI")

class DataIngestion:
    def __init__(self, data_ingestion_config:DataIngestionConfig):
        try:
            self.data_ingestion_config = data_ingestion_config
        except Exception as e:
            raise NetworkSecurityException(e, sys)

    def export_collection_as_dataframe(self):
        try:
            if not MONGO_DB_URL:
                raise ValueError("MONGO_URI environment variable is not set")
            database_name = self.data_ingestion_config.database_name
            collection_name = self.data_ingestion_config.collection_name
            with pymongo.MongoClient(MONGO_DB_URL) as mongo_client:
                collection = mongo_client[database_name][collection_name]
                df = pd.DataFrame(list(collection.find()))
            if df.empty:
                raise ValueError(f"Collection '{database_name}.{collection_name}' is empty")
            if "_id" in df.columns.to_list():
                df = df.drop(columns=["_id"])

            df.replace({"na":np.nan}, inplace=True)
            return df
        except Exception as e: 
            raise NetworkSecurityException(e, sys)

    def export_data_into_feature_store(self, dataframe:pd.DataFrame):
        try:
            feature_store_file_path = self.data_ingestion_config.feature_store_file_path
            dir_path = os.path.dirname(feature_store_file_path)
            os.makedirs(dir_path, exist_ok=True)
            dataframe.to_csv(feature_store_file_path, index = False, header = True)
            return dataframe
        except Exception as e:
            raise NetworkSecurityException(e, sys)

    def split_data_as_train_test(self, dataframe: pd.DataFrame):
        try:
            logging.info(
                f"Starting train-test split (ratio={self.data_ingestion_config.train_test_split_ratio}) on dataframe with shape {dataframe.shape}"
            )
            train_set, test_set = train_test_split(
                dataframe, test_size=self.data_ingestion_config.train_test_split_ratio, random_state=42
            )

            logging.info(
                f"Train-test split completed. Train shape: {train_set.shape}, Test shape: {test_set.shape}"
            )

            dir_path = os.path.dirname(self.data_ingestion_config.training_file_path)
            os.makedirs(dir_path, exist_ok=True)

            train_set.to_csv(
                self.data_ingestion_config.training_file_path, index = False, header = True
            )
            test_set.to_csv(
                self.data_ingestion_config.testing_file_path, index = False, header = True
            )
            logging.info(
                f"Saved train and test datasets to '{self.data_ingestion_config.training_file_path}' and '{self.data_ingestion_config.testing_file_path}'"
            )
        except Exception as e:
            raise NetworkSecurityException(e, sys)

    def initiate_data_ingestion(self):
        try:
            dataframe = self.export_collection_as_dataframe()
            dataframe = self.export_data_into_feature_store(dataframe)
            self.split_data_as_train_test(dataframe)
            dataingestionartifact = DataIngestionArtifact(trained_file_path=self.data_ingestion_config.training_file_path,
                                                          test_file_path=self.data_ingestion_config.testing_file_path)

            return dataingestionartifact
        except Exception as e:
            raise NetworkSecurityException(e, sys)