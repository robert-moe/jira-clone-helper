import logging

def get_logger(name):
    # RBM: Quick fix to log the HTTP requests to the console.
    # logging.basicConfig(level=logging.DEBUG)

    # Create a custom logger for the application
    logger = logging.getLogger(name)
    logger.handlers.clear()

    # Set the desired logging level for this logger
    logger.setLevel(logging.INFO)

    # Create a file handler for outputting logs to a file
    file_handler = logging.FileHandler(f"logs/{name}.log")

    # Set the format for the logs
    log_format = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(log_format)

    # Add the file handler to the custom logger
    logger.addHandler(file_handler)

    # Create and configure console handler
    console_handler = logging.StreamHandler()  # For console output
    console_handler.setFormatter(log_format)

    # Add the console handler to the custom logger
    logger.addHandler(console_handler)

    # Ensure logger only logs each message once by disabling propagation to higher-level loggers
    logger.propagate = False    

    return logger


