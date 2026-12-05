#!/bin/bash
set -u

mkdir -p /logs/verifier
env -u LD_PRELOAD -u FAKETIME -u FAKETIME_TIMESTAMP_FILE python3 /tests/llm_grader.py
