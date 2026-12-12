# macOS dotfiles

zsh と Bash で共通のエイリアスを使います。Git の名前、メールアドレス、Sourcetree 設定は端末ごとに管理します。

## セットアップ

クローンしたディレクトリで実行し、新しいターミナルを開きます。

```sh
./install.sh
```

既存の ~/.zshrc、~/.bashrc、~/.bash_profile、~/.gitconfig に読み込み設定を追記します。
変更前のファイルは ~/.dotfiles-backups/日時-PID/ に保存され、新規作成ファイルは created に記録されます。
同じ場所から再実行しても設定は重複しません。リンク済みのファイルは手動で確認してください。
リポジトリを移動するときは、各ファイルに追記された絶対パスも変更します。

## Homebrew と7日間の待機

基本ツールは Brewfile、開発用は Brewfile.dev、アプリは Brewfile.apps で管理します。
install.sh はパッケージを変更しません。Homebrew と Python 3 が必要です。

```sh
brew update
# 一覧を確認。インストールは行わない
/usr/bin/python3 scripts/brew-week.py
# 例。条件を満たした場合のみ導入・更新
/usr/bin/python3 scripts/brew-week.py --install direnv eza
```

公式の homebrew-core / homebrew-cask で168時間前の時点の定義と
Homebrew が認識する定義の SHA-256 を比較します。match は両時点で一致したことを示します。
上流の公開日時や途中の履歴は判定しません。配布情報だけの変更も保留します。

--install は一覧にある CLI 専用です。実行時依存も再帰的に照合し、変更・取得失敗・
廃止・無効・対応するビルド済みパッケージの欠落があれば一括で止めます。
Intel Mac では該当する配布物が少ないため保留が続く場合があります。
保留分は後日同じコマンドで再確認してください。緊急のセキュリティ修正は個別に判断します。

アプリは照合のみです。通常の brew install / upgrade / bundle、アプリの自動更新、
Homebrew 自体や手動導入のバイナリには待機期間が適用されません。
照合中は別のターミナルで Homebrew を更新しないでください。

## シェル

- ll は eza がなければ標準の ls を使います。
- dce は docker compose exec、drsp は web サービスで RSpec を実行します。
- skcd には sk、btprev には sk、bat、fd が必要です。
- Starship、zoxide、direnv、nodenv、goenv はインストール済みの場合に有効になります。
- Git の短縮形は git st、git cm などです。git rm は標準動作を維持します。

## 確認と復元

```sh
bash tests/smoke.sh
git config --global --includes alias.st
```

復元時はバックアップと現在のファイルを比較し、追記した行だけを取り除くか、
その後の編集がなければ元のファイルを戻します。created に記録されたファイルは
内容を確認してから不要なものだけ削除してください。パッケージは別管理です。
