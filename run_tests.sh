#!/bin/sh
docker-compose run -it sdgroup02 pytest tests/test_cleandata.py -v
docker-compose run -it sdgroup02 pytest tests/test_features.py -v
docker-compose run -it sdgroup02 pytest tests/test_linear_regression.py -v