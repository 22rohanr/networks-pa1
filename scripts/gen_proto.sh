#!/bin/bash
set -e

python -m grpc_tools.protoc \
  -I./protos \
  --python_out=. \
  --grpc_python_out=. \
  ./protos/grocery.proto

echo "Generated grocery_pb2.py and grocery_pb2_grpc.py in repo root"
