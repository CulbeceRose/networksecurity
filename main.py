from networksecurity.components import DataIngestion
from networksecurity.components import DataValidation
from networksecurity.exception import NetworkSecurityException
from networksecurity.logger import logging
from networksecurity.entity import DataIngestionConfig, DataValidationConfig
from networksecurity.entity import TrainingPipelineConfig
import sys

if __name__ == '__main__':
    try:
        trainingpipelineconfig = TrainingPipelineConfig()
        dataingestionconfig = DataIngestionConfig(trainingpipelineconfig)
        data_ingestion = DataIngestion(dataingestionconfig)
        logging.info("Initiate the data ingestion")
        dataingestionartifact = data_ingestion.initiate_data_ingestion()
        logging.info("Data Ingestion Completed")
        data_validation_config = DataValidationConfig(trainingpipelineconfig)
        data_validation = DataValidation(dataingestionartifact, data_validation_config)
        logging.info("Initiate the data Validation")
        data_validation_artifact = data_validation.initiate_data_validation()
        logging.info("Data Validation Completed")
        print(data_validation_artifact)

    except NetworkSecurityException:
        raise
    except Exception as e:
        raise NetworkSecurityException(e, sys)