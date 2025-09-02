import os

from config import Config
from logger import get_logger

class BaseClass:
    def __init__(self):
        self.config = Config()
        self.app_path = os.getcwd()
        self.logger = get_logger(self.config.default_logname)
        