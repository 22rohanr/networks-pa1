#!/bin/bash
set -e
cd "$(dirname "$0")/.."

python -m robots.robot robot-0 produce &
python -m robots.robot robot-1 dairy &
python -m robots.robot robot-2 bakery &
python -m robots.robot robot-3 meat &
python -m robots.robot robot-4 pantry &

wait
