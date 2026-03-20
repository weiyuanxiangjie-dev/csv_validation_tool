# CSV Validation Tool

config.yaml に基づいて CSV ファイルのバリデーションを行う CLI ツールです。

## 機能

以下の 4 つのバリデーションを実行します：

1. **必須列の存在チェック** - 指定した列が CSV に存在するか確認
2. **欠損値チェック** - 指定した列に空値や欠損値がないか確認
3. **重複チェック** - 指定した列に重複がないか確認
4. **データ型チェック** - 数値・日付として解釈できるか簡易判定

## セットアップ

```bash
pip install -r requirements.txt
```

## 使い方

```bash
python main.py <CSVファイルパス> [-c config/config.yaml]
```

### オプション

| オプション | 説明 | デフォルト |
|-----------|------|-----------|
| `csv_file` | バリデーション対象の CSV ファイル | (必須) |
| `-c`, `--config` | 設定ファイル (config.yaml) のパス | `config/config.yaml` |

### 実行例

**成功時（exit code 0）：**

```bash
$ python main.py sample_data/validation_success.csv
Validation passed
```

```bash
$ echo $?
0
```

**失敗時（exit code 1）：**

```bash
$ python main.py sample_data/validation_error.csv
Validation failed:
  - [REQUIRED_COLUMNS] 必須列が存在しません: price
  - [NOT_NULL] 列 'name' に欠損値があります (行: 3) (列: name)
  - [UNIQUE] 列 'id' で重複が検出されました (値: 1, 行: [2, 3]) (列: id)
  - [TYPE_CHECK] 列 'created_at' の値 'not_a_date' は型 'date' として解釈できません (行: 3) (列: created_at)
  - [TYPE_CHECK] 列 'created_at' の値 '2024/13/40' は型 'date' として解釈できません (行: 4) (列: created_at)
```

```bash
$ echo $?
1
```

## config.yaml の説明

`config/config.yaml` でバリデーションルールを定義します。

| キー | 型 | 説明 |
|-----|-----|------|
| `required_columns` | 配列 | 必須で存在する列名のリスト |
| `not_null` | 配列 | 欠損値を許可しない列名のリスト |
| `unique_columns` | 配列 | 重複を許可しない列名のリスト |
| `column_types` | オブジェクト | 列名とデータ型の対応（`number`, `date`） |

### 設定例

```yaml
required_columns:
  - id
  - name
  - price
  - created_at

not_null:
  - id
  - name
  - price
  - created_at

unique_columns:
  - id

column_types:
  id: number
  price: number
  created_at: date
```

### 対応データ型

- **number** - 数値として解釈できるか（整数・小数）
- **date** - 日付として解釈できるか（YYYY-MM-DD, YYYY/MM/DD, YYYY.MM.DD 形式）

## ディレクトリ構造

```
csv_validation_tool/
├── main.py                 # CLI エントリーポイント
├── validator/
│   ├── __init__.py
│   ├── validator.py        # バリデーター本体
│   ├── type_checker.py     # 型チェック
│   └── utils.py            # 共通ユーティリティ
├── config/
│   └── config.yaml         # 設定ファイル
├── sample_data/
│   ├── validation_success.csv  # 成功例
│   └── validation_error.csv    # 失敗例
├── tests/
│   └── test_validator.py   # テスト
├── README.md
└── requirements.txt
```

## テストの実行

```bash
pytest tests/ -v
```

## 依存関係

- pandas >= 2.0.0
- PyYAML >= 6.0
- pytest >= 7.0.0（開発時）
