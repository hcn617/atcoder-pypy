# AtCoder PyPy Docker

2026/12/03時点でAtCoderのPyPyと同じバージョン・ライブラリを使用できるDocker環境です。

cloneして好きに改変して使ってください！

# 環境

## Host Environment

| Item | Specification |
|---|---|
| Device | MacBook Air (13-inch, 2024) |
| CPU | Apple M3 |
| Memory | 24GB |
| OS | macOS 26.3.1 |
| Docker | Docker Desktop |
| Editor | Visual Studio Code |
| Extension | Dev Containers |

## Container Environment

| Item | Specification |
|---|---|
| OS | Ubuntu 24.04 |
| Architecture | Linux x86_64 (amd64) |
| Python | PyPy 3.11-v7.3.20 |
| Node.js | Ubuntu 24.04 package |
| Package manager | pip / npm |

## コンテナ起動

`cmd + shift + P` で `Dev Containers: Open Workspace in Container コンテナーでワークスペースを開く` を選択。

筆者環境だと40分くらいかかりました。初回だけなので許してください。

# ログイン

[atcoder](https://atcoder.jp/)を開きます。

Chromeの開発者ツールを開きます。

1. Option + Command + I で開発者ツールを表示
2. Application タブを選択
3. Storage → Cookies → https://atcoder.jp
4. REVEL_SESSION の Value をコピー

その後ターミナルで `aclogin` と入力。

先ほどコピーした REVEL_SESSION の Value を貼り付ける。

これでログインできるはずです。

確認コマンド2つ
1. `acc session`
2. `oj login --check https://atcoder.jp/`

この2コマンドどちらもログイン成功していればokです。


# 使い方

`./fetch_samples.sh` でテストケースを引っ張ってきます。
全部のサンプルをとってくるときは、 `a` を押すと全ての問題を選択できます。

`./test_contest.sh` で書いたコードがテストケースに通るかどうか試せます。

`contests/{contest_name}/{problem_number}/main.py` の中身は、 `template.py` を使用しています。自分好みに編集してください。
