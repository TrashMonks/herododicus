from logging import DEBUG, StreamHandler, getLogger
from discord.utils import setup_logging

log = getLogger()
_handler = StreamHandler()
_handler.setLevel(DEBUG)
setup_logging(handler=_handler, level=DEBUG)
