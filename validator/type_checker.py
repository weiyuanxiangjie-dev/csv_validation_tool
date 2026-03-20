"""簡易的な型チェックを担当するモジュール。"""

from datetime import datetime


class TypeChecker:
    """
    簡易的な型チェックを行うクラス。
    将来的に厳密な型チェックを追加できるように拡張性を持たせる。
    """

    @staticmethod
    def is_number(value: str) -> bool:
        """
        文字列が数字として解釈できるか判定する。

        Args:
            value: チェック対象の文字列

        Returns:
            数字として解釈できる場合True
        """
        if value is None or (isinstance(value, str) and value.strip() == ""):
            return False
        try:
            float(str(value).strip())
            return True
        except (ValueError, TypeError):
            return False

    @staticmethod
    def is_date(value: str) -> bool:
        """
        文字列が日付として解釈できるか簡易判定する。
        対応フォーマット: YYYY-MM-DD, YYYY/MM/DD, YYYY.MM.DD

        Args:
            value: チェック対象の文字列

        Returns:
            日付として解釈できる場合True
        """
        if value is None or (isinstance(value, str) and value.strip() == ""):
            return False

        value_str = str(value).strip()

        # 一般的な日付フォーマット
        date_formats = [
            "%Y-%m-%d",
            "%Y/%m/%d",
            "%Y.%m.%d",
            "%Y-%m-%d %H:%M:%S",
            "%Y/%m/%d %H:%M:%S",
        ]

        for fmt in date_formats:
            try:
                datetime.strptime(value_str, fmt)
                return True
            except (ValueError, TypeError):
                continue

        return False

    @classmethod
    def check_type(cls, value: str, expected_type: str) -> bool:
        """
        期待する型に対して値をチェックする。

        Args:
            value: チェック対象の値
            expected_type: 期待する型 ("number", "date", "string" など)

        Returns:
            型が一致する場合True
        """
        type_checkers = {
            "number": cls.is_number,
            "date": cls.is_date,
        }

        checker = type_checkers.get(expected_type.lower())
        if checker is None:
            # 未対応の型はスキップ（stringなど）
            return True

        return checker(value)
