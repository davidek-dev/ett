#!/bin/sh
# filepath: /Users/marvinheydorn/UNI/Software Entwicklung/group02/run_tests.sh

# Führt die Tests im Container aus
#docker exec -it group02-sdgroup02-1 pytest tests/test_cleandata.py -v
docker-compose exec -it sdgroup02 pytest tests/test_cleandata.py -v
docker-compose exec -it sdgroup02 pytest tests/test_features.py -v
docker-compose exec -it sdgroup02 pytest tests/test_linear_regression.py -v