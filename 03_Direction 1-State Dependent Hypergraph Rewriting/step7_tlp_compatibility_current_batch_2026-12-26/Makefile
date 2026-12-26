CXX ?= g++
CXXFLAGS ?= -O2 -Wall -Wextra -std=c++20

.PHONY: all test clean

all: verify_kat bench_q4

verify_kat: verify_kat.cpp
	$(CXX) $(CXXFLAGS) -o verify_kat verify_kat.cpp

bench_q4: bench_q4.cpp
	$(CXX) $(CXXFLAGS) -o bench_q4 bench_q4.cpp

test: all
	python3 f4_reference.py
	python3 tlp_interface.py
	./verify_kat
	./bench_q4

clean:
	rm -f verify_kat bench_q4
