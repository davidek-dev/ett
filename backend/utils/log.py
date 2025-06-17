import logging
import colorlog
import sys

level = logging.DEBUG

fmt_s = "%(white)s%(asctime)s%(reset)s | %(log_color)s%(levelname)s%(reset)s | %(blue)s%(filename)s:%(lineno)s%(reset)s | %(log_color)s%(message)s%(reset)s"

stdout = colorlog.StreamHandler(stream=sys.stdout)
stdout.setFormatter(colorlog.ColoredFormatter(fmt_s))

# Configure root logger
logging.basicConfig(
    level=level,
    format=fmt_s,
    handlers=[stdout],
)

# Use this one
log = logging.getLogger("Default")
log.info(f"Logger initialized with level: {logging.getLevelName(level)}")