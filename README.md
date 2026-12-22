# geoscience-spirit

地球科学（地質・火山・地震・地球化学・地球物理・気象海洋・古生物・惑星科学など）のデータを解析・解釈し、作業仮説を検討するための AI スキル（Agent Skills 標準準拠）です。

少数標本・非均質・非独立・残存や観測の偏りを持つデータに対し、`p` 値による機械的な判決を避け、**物理・地質の仕組みから掘り下げるアクセル**と**過学習・重複カウント・後付け解釈を止めるブレーキ**の両方を AI に持たせます。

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

## 各 AI 環境への導入方法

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
