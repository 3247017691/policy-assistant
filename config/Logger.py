import logging  # Python Internallog
import os       # Used forPathOperations
from config import config_manager  # GlobalConfigurationManager

current_file_path = os.path.abspath(__file__)           # CurrentFileAbsolutePath
current_dir_path = os.path.dirname(current_file_path)   # Directory ofcurrentfile
project_root = os.path.dirname(current_dir_path)        # ProjectRootDirectory


log_file_path = None
logger_file = config_manager.get("server.logger.file")
if logger_file:
    log_file_path = os.path.join(project_root, logger_file)

def setup_logging(log_file: str = log_file_path):
    """Initialize thelog. (Do notduplicateaddingprocessors.))"""

    logger = logging.getLogger("INSURANCE-AGENT")


    level = logging.getLevelName(config_manager.get("server.logger.level"))
    logger.setLevel(level)  # SetLogLevel


    if not logger.handlers:

        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

        if logger_file:

            os.makedirs(os.path.dirname(log_file), exist_ok=True)


            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(level)       # Documentloglevel
            file_handler.setFormatter(formatter)  # SettingsFormat
            logger.addHandler(file_handler)     # Add toLog

        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)       # ConsoleLogLevel
        console_handler.setFormatter(formatter)  # SettingsFormat
        logger.addHandler(console_handler)    # Add toLog

    return logger

logger = setup_logging()
