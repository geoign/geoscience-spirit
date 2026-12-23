# geoscience-spirit

地球科学（地質・火山・地震・地球化学・地球物理・気象海洋・古生物・惑星科学など）のデータを解析・解釈し、作業仮説を検討するための AI スキル（Agent Skills 標準準拠）です。

少数標本・非均質・非独立・残存や観測の偏りを持つデータに対し、`p` 値による機械的な判決を避け、**物理・地質の仕組みから掘り下げるアクセル**と**過学習・重複カウント・後付け解釈を止めるブレーキ**の両方を AI に持たせます。

## ねらい：AI への「精神注入プロンプト」

多くの AI は、標本が少ない、有意差が出ないというだけで「仮説は支持されない」「標本を増やすべきだ」と答え、そこで考えるのをやめがちです。その一点がどれほど得がたいデータなのかを、軽く見ているのです。

地球科学のデータは、長年の観察や費用のかかる調査、偶然の出会いによってようやく得られたもので、簡単には増やせません。少ない標本で有意にならないことも、「効果がない」ことの証明にはなりません。

このスキルは、データの価値を軽く見る AI の癖を調整し、手元のデータを深く分析させるための「精神注入プロンプト」です。新しい知識や計算機能を足すのではなく、データに向き合う姿勢を変えます。ただし、都合のよい結論を作らせるものではありません。仮説を信じて探したあとに、偶然や思い込みではないかを必ず点検させます。

## はじめての方へ：簡単な使い方

プログラミングの知識は要りません。まず試すなら方法 1、続けて使うなら方法 2 が向いています。

### 方法 1：ファイルをチャット欄に添付する（いちばん簡単）

ChatGPT、Claude、Gemini など、ファイルを添付できる AI ならインストールなしで使えます。

1. [SKILL.md のページ](https://github.com/geoign/geoscience-spirit/blob/master/skills/geoscience-spirit/SKILL.md)を開き、ファイル表示の右上にあるダウンロードボタン（Download raw file）を押して保存します。
2. 保存した `SKILL.md` を、AI のチャット欄に添付します。調べたいデータがあれば一緒に添付します。
3. 次のように頼みます。

```text
添付した SKILL.md の指針に従って、このデータから何が読み取れるか検討してください。
```

`.md` ファイルを添付できない場合は、中身をすべてコピーしてチャット欄に貼り付けても同じです。効果はその会話の中だけなので、新しい会話ではもう一度添付してください。

### 方法 2：AI に URL を渡して導入を頼む

Claude Code、Codex、Gemini CLI、Antigravity のように、パソコンのファイルを操作できる AI を使っている場合は、次の文をそのまま送ってください。

```text
https://github.com/geoign/geoscience-spirit
このスキルを、あなたの環境に導入してください。
README の手順に従い、終わったら導入した場所と使い方を教えてください。
```

途中でファイルの保存やコマンドの実行の許可を求められたら、内容を確かめて許可します。導入後は新しい会話を始め、「このデータから仮説を検討して」のように頼めば、AI が必要に応じてこの指針を読み込みます。

ブラウザーで使うチャット型の AI は、URL を渡しても導入まではできないことがあります。その場合は方法 1 を使ってください。

## ディレクトリ構成

```text
geoscience_spirit/
├── skills/
│   └── geoscience-spirit/
│       ├── SKILL.md          # Codex / Gemini / Claude 共通の正本
│       └── agents/openai.yaml  # Codex の表示名・短い説明・入力例
├── plugin.json               # Antigravity プラグイン用マニフェスト
├── .agents/
│   └── skills.json           # Antigravity 用。Codex の探索先は下記参照
├── manage_skill.py           # 検証・ZIP/プロンプト生成・各環境への導入スクリプト（標準ライブラリのみ）
├── AGENTS.md                 # リポジトリ編集・運用規約
└── dist/                     # build で生成（Git 管理外）
    ├── geoscience-spirit.zip          # Claude.ai / Claude Desktop アップロード用
    └── geoscience_spirit_prompt.md    # Gemini Gems / Claude Projects 貼り付け用（frontmatter 除去済）
```

## 検証と配布ファイルのビルド

`SKILL.md` を編集したら、以下のコマンドで仕様検証（文字数上限・禁止文字・UTF-8 BOM なし等）と配布物生成を行います。

```powershell
python -X utf8 manage_skill.py check
python -X utf8 manage_skill.py build
```

## 各 AI 環境への導入方法（詳細）

以下のコマンドは、このリポジトリを取得し、そのフォルダーの中で実行します（Python が必要です）。

```powershell
git clone https://github.com/geoign/geoscience-spirit.git
cd geoscience-spirit
```

Python がない環境では、`skills/geoscience-spirit/` フォルダーを各環境のスキル置き場にコピーしても導入できます。

### 1. Gemini（Antigravity / Gemini CLI / Gems）

- **Antigravity（グローバルプラグインとして導入・推奨）**
  設定画面の Plugins 一覧から ON/OFF を切り替えられます。
  ```powershell
  python -X utf8 manage_skill.py install --target antigravity-plugin
  ```
- **Antigravity（グローバルスキルとして直接導入）**
  ```powershell
  python -X utf8 manage_skill.py install --target antigravity
  ```
- **Gemini CLI（グローバルスキル）**
  ```powershell
  python -X utf8 manage_skill.py install --target gemini-cli
  ```
- **個別プロジェクトだけに導入（`.agents/skills/geoscience-spirit/`）**
  ```powershell
  python -X utf8 manage_skill.py install --target project-gemini --project "D:\path\to\project"
  ```
- **Gemini Gems / Google AI Studio**
  `build` で生成される `dist/geoscience_spirit_prompt.md` の内容をカスタム指示（System Instructions）に貼り付けます。

### 2. Claude（Claude Code / Claude.ai / Claude Desktop）

- **Claude Code（グローバルスキル：`~/.claude/skills/geoscience-spirit/`）**
  自動呼び出しのほか、`/geoscience-spirit` スラッシュコマンドとしても利用できます。
  ```powershell
  python -X utf8 manage_skill.py install --target claude-code
  ```
- **Claude Code（個別プロジェクト：`<project>/.claude/skills/geoscience-spirit/`）**
  ```powershell
  python -X utf8 manage_skill.py install --target project-claude --project "D:\path\to\project"
  ```
- **Claude.ai / Claude Desktop（Web・デスクトップアプリの Skills 機能）**
  `build` で生成される `dist/geoscience-spirit.zip` を、Claude のサイドバーの **Plugins**（claude.ai/plugins）> **Add** > **Upload plugin** からアップロードします。サイドバーに **Customize** が出る旧画面では、**Customize > Skills** の「+」> **Create skill** > **Upload a skill** を使います。
- **Claude Projects**
  `dist/geoscience_spirit_prompt.md` を Project Instructions に貼り付けて使うこともできます。

### 3. Codex

このリポジトリのルートから実行します。通常はユーザー全体か個別プロジェクトのどちらか一方を選びます。

**ユーザー全体**（`~/.agents/skills/geoscience-spirit/`）

```powershell
python -X utf8 manage_skill.py install --target codex
python -X utf8 manage_skill.py status --target codex
```

**個別プロジェクト**（`<project>/.agents/skills/geoscience-spirit/`）

```powershell
python -X utf8 manage_skill.py install --target project-codex --project "D:\path\to\project"
```

`project-codex` と `project-gemini` は同じフォルダーを共有します。どちらで更新しても Codex の表示設定を含み、どちらで削除しても両方から使えなくなります。Claude 用 ZIP と Claude Code、Gemini CLI、Antigravity の専用導入先には Codex 用の表示設定を含めません。

Codex はこのリポジトリ直下の `skills/` や `.agents/skills.json` からは自動登録しません。導入後、Codex CLI の `/skills` か入力欄の `$` で確認できます。明示的に使う場合の例です。

```text
$geoscience-spirit
このデータから海底カルデラの形成条件に関する作業仮説を検討し、
次の航海で観測点を一つだけ選ぶならどこがよいか提案してください。
```

正本や表示設定を変更した後は、同じ `install` コマンドで更新します。導入済みの同名フォルダーは置き換わります。反映されない場合は Codex を再起動してください。[Codex のスキル仕様](https://learn.chatgpt.com/docs/build-skills)

## 同期状態の確認・アンインストール

```powershell
# 導入先と正本の一致を確認（Codex と共通プロジェクトでは表示設定も照合）
python -X utf8 manage_skill.py status --target codex antigravity-plugin claude-code

# アンインストール
python -X utf8 manage_skill.py uninstall --target antigravity-plugin
python -X utf8 manage_skill.py uninstall --target codex
```

## ライセンス

[MIT License](LICENSE)
