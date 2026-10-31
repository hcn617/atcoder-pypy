#!/bin/bash

read -p "input contest name: " contest_name

cd contests

acc new "$contest_name"

cd "$contest_name"

# 作成された問題フォルダそれぞれに main.py を作成
for problem in */; do
    touch "${problem}main.py"
done
