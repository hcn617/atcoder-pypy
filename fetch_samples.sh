#!/bin/bash

set -euo pipefail

read -r -p "input contest name: " contest_name

base_dir="$(pwd)"
template_file="$base_dir/template.py"

if [ ! -f "$template_file" ]; then
    echo "Error: $template_file が見つかりません。" >&2
    exit 1
fi

cd "$base_dir/contests"

acc new "$contest_name"

cd "$contest_name"

# main.pyを作成
for problem in */; do
    [ -d "$problem" ] || continue
    problem_number="${problem%/}"
    {
        printf '"""%s-%s"""\n' "$contest_name" "$problem_number"
        cat "$template_file"
    } > "${problem}main.py"
done

if command -v ruff >/dev/null 2>&1; then
    find . -mindepth 2 -maxdepth 2 -name "main.py" -exec ruff format {} +
fi
find . -name ".ruff_cache" -type d -exec rm -rf {} +

# 直近のコンテスト名をテキストファイルに保存
state_file="$base_dir/latest_contest.txt"
printf '%s\n' "$contest_name" > "$state_file"
