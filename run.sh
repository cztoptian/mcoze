#!/bin/bash
if [ -e ./CA/cakey.pem ]; then
  echo "Running SSL mode is HTTPS/WSS..."
  uvicorn apps.main:app --host 0.0.0.0 --port -8000 --ssl-keyfile .CA/cakey.pem --ssl-certfile .CA/CA/cacert.pem
else
  echo "Running SSL mode is HTTP/WS..."
  uvicorn apps.main:app --host 0.0.0.0 --port 8000
fi