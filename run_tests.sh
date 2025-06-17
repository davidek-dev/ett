#!/bin/sh
# filepath: /Users/marvinheydorn/UNI/Software Entwicklung/group02/run_tests.sh

# Führt die Tests im Container aus
#docker run -it group02-sdgroup02-1 pytest tests/test_cleandata.py -v
docker-compose run -it sdgroup02 pytest tests/test_cleandata.py -v
docker-compose run -it sdgroup02 pytest tests/test_features.py -v
docker-compose run -it sdgroup02 pytest tests/test_linear_regression.py -v