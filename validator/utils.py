"""共通ユーティリティ関数をまとめるモジュール。"""


def format_error_message(error_type: str, message: str, row: int | None = None, column: str | None = None) -> str:
    """
    エラーメッセージを整形する。

    Args:
        error_type: エラーの種類
        message: エラーメッセージ
        row: 行番号（1始まり、オプション）
        column: 列名（オプション）

    Returns:
        整形されたエラーメッセージ
    """
    parts = [f"[{error_type}] {message}"]
    if row is not None:
        parts.append(f" (行: {row})")
    if column is not None:
        parts.append(f" (列: {column})")
    return "".join(parts)


def format_errors_for_display(errors: list[str]) -> str:
    """
    エラー一覧を表示用に整形する。

    Args:
        errors: エラーメッセージのリスト

    Returns:
        整形されたエラー一覧文字列
    """
    if not errors:
        return ""
    return "\n".join(f"  - {err}" for err in errors)
