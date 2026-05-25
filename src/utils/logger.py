import logging
import sys
from pathlib import Path


def setup_logging(log_file= "logs/app.log"):
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
                level=logging.INFO,
                format="%(asctime)s - %(levelname)s - [%(filename)s : %(lineno)d] - %(message)s",
                handlers=[
                    logging.FileHandler(log_file, encoding="utf-8"),
                    logging.StreamHandler(sys.stdout)
                ] 
    )