#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

CXX="${CXX:-g++}"
CXXFLAGS="${CXXFLAGS:--O2 -Wall -Wextra -std=c++20}"
{
    echo "=== Compiling C++ targets ==="
    "$CXX" $CXXFLAGS -o verify_kat verify_kat.cpp
    "$CXX" $CXXFLAGS -o bench_q4 bench_q4.cpp

    echo "=== Running f4_reference.py ==="
    python3 f4_reference.py

    echo "=== Running tlp_interface.py ==="
    python3 tlp_interface.py

    echo "=== Running verify_kat ==="
    ./verify_kat

    echo "=== Running bench_q4 (includes KAT check) ==="
    ./bench_q4
} 2>&1 | tee test_run.log
