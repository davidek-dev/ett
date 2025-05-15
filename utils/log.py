import logging
import colorlog
import sys

stdout = colorlog.StreamHandler(stream=sys.stdout)

fmt = colorlog.ColoredFormatter(
    # %(name)s: ...  | %(process)d >>> %(log_color)s%(message)s%(reset)s
    "%(white)s%(asctime)s%(reset)s | %(log_color)s%(levelname)s%(reset)s | %(blue)s%(filename)s:%(lineno)s%(reset)s | %(log_color)s%(message)s%(reset)s",
)
stdout.setFormatter(fmt)

log = logging.getLogger("Default")
log.addHandler(stdout)
log.setLevel(logging.DEBUG)