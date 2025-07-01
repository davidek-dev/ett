#!/bin/sh
docker-compose run -T backend pytest tests/test_cleandata.py -v
docker-compose run -T backend pytest tests/test_features.py -v
docker-compose run -T backend pytest tests/test_linear_regression.py -v
docker-compose run -T backend pytest tests/test_fahrzeit.py -v