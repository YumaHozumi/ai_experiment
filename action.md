以下は、指定されたURLのマークダウン形式のコンテンツです。

-----

## GitHub Actionsでスペースを管理する

GitHub Actionsを使用して、アプリをGitHubリポジトリと同期させることができます。10MBを超えるファイルの場合、SpacesにはGit-LFSが必要であることに注意してください。Git-LFSを使用したくない場合は、ファイルを確認して履歴を確認する必要がある場合があります。BFG Repo-Cleanerなどのツールを使用して、履歴から大きなファイルを削除します。BFG Repo-Cleanerは、リポジトリのローカルコピーをバックアップとして保持します。

まず、GitHubリポジトリとSpacesアプリを一緒に設定する必要があります。Spacesアプリを既存のGitリポジトリに追加のリモートとして追加します。

```bash
git remote add space https://huggingface.co/spaces/HF_USERNAME/SPACE_NAME
```

次に、`--force` pushを使用して、すべてを初めて同期します。

```bash
git push --force space main
```

次に、mainブランチをSpacesにプッシュするGitHub Actionを設定します。以下の例では、`HF_USERNAME`をユーザー名に、`SPACE_NAME`をスペース名に置き換えます。

GitHubシークレットを`HF_TOKEN`で作成します。Hugging Face APIトークンは、Hugging FaceプロファイルのAPIトークンにあります。

```yaml
name: Sync to Hugging Face hub
on:
  push:
    branches: [main]
  # to run this workflow manually from the Actions tab
  workflow_dispatch:

jobs:
  sync-to-hub:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
        with:
          fetch-depth: 0
          lfs: true
      - name: Push to hub
        env:
          HF_TOKEN: ${{ secrets.HF_TOKEN }}
        run: git push https://HF_USERNAME:$HF_TOKEN@huggingface.co/spaces/HF_USERNAME/SPACE_NAME main
```

最後に、新しいプルリクエストのファイルサイズを自動的にチェックするActionを作成します。

```yaml
name: Check file size
on:
  # or directly `on: [push]` to run the action on every push on any branch
  pull_request:
    branches: [main]
  # to run this workflow manually from the Actions tab
  workflow_dispatch:

jobs:
  sync-to-hub:
    runs-on: ubuntu-latest
    steps:
      - name: Check large files
        uses: ActionsDesk/lfs-warning@v2.0
        with:
          filesizelimit: 10485760 # this is 10MB so we can sync to HF Spaces
```