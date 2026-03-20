"""CSVバリデーションを実行するValidatorクラス。"""

import pandas as pd

from validator.type_checker import TypeChecker
from validator.utils import format_error_message


class Validator:
    """
    config.yamlに基づいてCSVファイルのバリデーションを行うクラス。
    """

    def __init__(self, config: dict):
        """
        Args:
            config: config.yamlから読み込んだ設定辞書
        """
        self.config = config
        self.errors: list[str] = []
        self.type_checker = TypeChecker()

    def validate(self, df: pd.DataFrame) -> list[str]:
        """
        バリデーションを実行し、エラーリストを返す。

        Args:
            df: バリデーション対象のDataFrame

        Returns:
            エラーメッセージのリスト
        """
        self.errors = []

        self._check_required_columns(df)
        self._check_not_null(df)
        self._check_unique(df)
        self._check_column_types(df)

        return self.errors

    def _check_required_columns(self, df: pd.DataFrame) -> None:
        """必須列の存在チェック。"""
        required_columns = self.config.get("required_columns", [])
        if not required_columns:
            return

        missing = [col for col in required_columns if col not in df.columns]
        if missing:
            self.errors.append(
                format_error_message(
                    "REQUIRED_COLUMNS",
                    f"必須列が存在しません: {', '.join(missing)}",
                )
            )

    def _check_not_null(self, df: pd.DataFrame) -> None:
        """欠損値チェック。"""
        not_null_columns = self.config.get("not_null", [])
        if not not_null_columns:
            return

        for col in not_null_columns:
            if col not in df.columns:
                continue  # 必須列チェックで既に検出される

            null_indices = df[df[col].isna() | (df[col].astype(str).str.strip() == "")].index
            for idx in null_indices:
                row_num = idx + 2  # 1-based, headerが1行目
                self.errors.append(
                    format_error_message(
                        "NOT_NULL",
                        f"列 '{col}' に欠損値があります",
                        row=row_num,
                        column=col,
                    )
                )

    def _check_unique(self, df: pd.DataFrame) -> None:
        """重複チェック。"""
        unique_columns = self.config.get("unique_columns", [])
        if not unique_columns:
            return

        for col in unique_columns:
            if col not in df.columns:
                continue

            duplicates = df[df.duplicated(subset=[col], keep=False)]
            if duplicates.empty:
                continue

            # 重複している値ごとにエラーを追加
            duplicated_values = duplicates[col].drop_duplicates()
            for val in duplicated_values:
                dup_indices = df[df[col] == val].index.tolist()
                row_nums = [idx + 2 for idx in dup_indices]
                self.errors.append(
                    format_error_message(
                        "UNIQUE",
                        f"列 '{col}' で重複が検出されました (値: {val}, 行: {row_nums})",
                        column=col,
                    )
                )

    def _check_column_types(self, df: pd.DataFrame) -> None:
        """データ型チェック。"""
        column_types = self.config.get("column_types", {})
        if not column_types:
            return

        for col, expected_type in column_types.items():
            if col not in df.columns:
                continue

            for idx, value in df[col].items():
                # 欠損値は not_null でチェック済みのためスキップ
                if pd.isna(value) or (isinstance(value, str) and value.strip() == ""):
                    continue

                str_value = str(value).strip()
                if not self.type_checker.check_type(str_value, expected_type):
                    row_num = idx + 2
                    self.errors.append(
                        format_error_message(
                            "TYPE_CHECK",
                            f"列 '{col}' の値 '{value}' は型 '{expected_type}' として解釈できません",
                            row=row_num,
                            column=col,
                        )
                    )
