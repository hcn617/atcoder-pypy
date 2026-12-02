#!/bin/bash

set -euo pipefail

base_dir="$(pwd)"
state_file="$base_dir/latest_contest.txt"

if [ ! -f "$state_file" ]; then
    echo "Error: $state_file が見つかりません。" >&2
    exit 1
fi

contest_name="$(tr -d '\r\n' < "$state_file")"
if [ -z "$contest_name" ]; then
    echo "Error: $state_file が空です。" >&2
    exit 1
fi

read -r -p "input problem number: " problem_number
if [ -z "$problem_number" ]; then
    echo "Error: 問題番号を入力してください。" >&2
    exit 1
fi

target_dir="$base_dir/contests/$contest_name/$problem_number"
if [ ! -d "$target_dir" ]; then
    echo "Error: ディレクトリが見つかりません: $target_dir" >&2
    exit 1
fi

cd "$target_dir"
oj test -c "python3 main.py" -d tests
