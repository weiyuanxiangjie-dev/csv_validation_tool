"""CSVバリデーションツールのCLIエントリーポイント。"""

import argparse
import sys
from pathlib import Path

import pandas as pd
import yaml

from validator import Validator
from validator.utils import format_errors_for_display


def load_config(config_path: str) -> dict:
    """config.yamlを読み込む。"""
    with open(config_path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_csv(csv_path: str) -> pd.DataFrame:
    """CSVファイルを読み込む。"""
    return pd.read_csv(csv_path, dtype=str)


def main() -> int:
    """CLIのメイン処理。"""
    parser = argparse.ArgumentParser(description="CSVファイルのバリデーションツール")
    parser.add_argument(
        "csv_file",
        help="バリデーション対象のCSVファイルパス",
    )
    parser.add_argument(
        "-c",
        "--config",
        default="config/config.yaml",
        help="設定ファイルのパス (デフォルト: config/config.yaml)",
    )
    args = parser.parse_args()

    # パスの解決
    base_dir = Path(__file__).parent
    config_path = Path(args.config) if Path(args.config).is_absolute() else base_dir / args.config
    csv_path = Path(args.csv_file) if Path(args.csv_file).is_absolute() else base_dir / args.csv_file

    if not config_path.exists():
        print(f"エラー: 設定ファイルが見つかりません: {config_path}", file=sys.stderr)
        return 1

    if not csv_path.exists():
        print(f"エラー: CSVファイルが見つかりません: {csv_path}", file=sys.stderr)
        return 1

    try:
        config = load_config(config_path)
        df = load_csv(csv_path)
    except Exception as e:
        print(f"エラー: ファイルの読み込みに失敗しました: {e}", file=sys.stderr)
        return 1

    validator = Validator(config)
    errors = validator.validate(df)

    if not errors:
        print("Validation passed")
        return 0

    print("Validation failed:")
    print(format_errors_for_display(errors))
    return 1


if __name__ == "__main__":
    sys.exit(main())
