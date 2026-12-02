#!/bin/bash

set -euo pipefail

read -p "input contest name: " contest_name

base_dir="$(pwd)"
cd "$base_dir/contests"

acc new "$contest_name"

cd "$contest_name"

# 作成された問題フォルダそれぞれに main.py を作成
for problem in */; do
    [ -d "$problem" ] && touch "${problem}main.py"
done

# 直近のコンテスト名をテキストファイルに保存
state_file="$base_dir/latest_contest.txt"
printf '%s\n' "$contest_name" > "$state_file"
