"""Validatorクラスのテスト。"""

import pandas as pd
import pytest
from pathlib import Path

from validator import Validator, TypeChecker


# テスト用のベースディレクトリ
BASE_DIR = Path(__file__).parent.parent


class TestTypeChecker:
    """TypeCheckerのテスト。"""

    def test_is_number_valid_integer(self):
        assert TypeChecker.is_number("123") is True

    def test_is_number_valid_float(self):
        assert TypeChecker.is_number("123.45") is True

    def test_is_number_invalid(self):
        assert TypeChecker.is_number("abc") is False

    def test_is_number_empty(self):
        assert TypeChecker.is_number("") is False

    def test_is_date_valid_format(self):
        assert TypeChecker.is_date("2024-01-01") is True
        assert TypeChecker.is_date("2024/01/05") is True

    def test_is_date_invalid(self):
        assert TypeChecker.is_date("not_a_date") is False
        assert TypeChecker.is_date("2024/13/40") is False  # 無効な月・日

    def test_is_date_empty(self):
        assert TypeChecker.is_date("") is False


class TestValidatorRequiredColumns:
    """必須列チェックのテスト。"""

    def test_missing_required_column(self):
        config = {"required_columns": ["id", "name", "price"]}
        df = pd.DataFrame({"id": [1], "name": ["test"]})  # price がない
        validator = Validator(config)
        errors = validator.validate(df)
        assert any("REQUIRED_COLUMNS" in e and "price" in e for e in errors)

    def test_all_required_columns_present(self):
        config = {"required_columns": ["id", "name"]}
        df = pd.DataFrame({"id": [1], "name": ["test"]})
        validator = Validator(config)
        errors = validator.validate(df)
        assert not any("REQUIRED_COLUMNS" in e for e in errors)


class TestValidatorNotNull:
    """欠損値チェックのテスト。"""

    def test_null_value_detected(self):
        config = {"not_null": ["name"]}
        df = pd.DataFrame({"name": ["Alice", "", "Bob"]})
        validator = Validator(config)
        errors = validator.validate(df)
        assert any("NOT_NULL" in e and "name" in e for e in errors)

    def test_no_null_values(self):
        config = {"not_null": ["name"]}
        df = pd.DataFrame({"name": ["Alice", "Bob"]})
        validator = Validator(config)
        errors = validator.validate(df)
        assert not any("NOT_NULL" in e for e in errors)


class TestValidatorUnique:
    """重複チェックのテスト。"""

    def test_duplicate_detected(self):
        config = {"unique_columns": ["id"]}
        df = pd.DataFrame({"id": [1, 1, 2]})
        validator = Validator(config)
        errors = validator.validate(df)
        assert any("UNIQUE" in e and "id" in e for e in errors)

    def test_no_duplicates(self):
        config = {"unique_columns": ["id"]}
        df = pd.DataFrame({"id": [1, 2, 3]})
        validator = Validator(config)
        errors = validator.validate(df)
        assert not any("UNIQUE" in e for e in errors)


class TestValidatorTypeCheck:
    """データ型チェックのテスト。"""

    def test_invalid_number_type(self):
        config = {"column_types": {"price": "number"}}
        df = pd.DataFrame({"price": ["abc"]})
        validator = Validator(config)
        errors = validator.validate(df)
        assert any("TYPE_CHECK" in e and "price" in e for e in errors)

    def test_invalid_date_type(self):
        config = {"column_types": {"created_at": "date"}}
        df = pd.DataFrame({"created_at": ["not_a_date"]})
        validator = Validator(config)
        errors = validator.validate(df)
        assert any("TYPE_CHECK" in e and "created_at" in e for e in errors)

    def test_valid_types(self):
        config = {"column_types": {"price": "number", "created_at": "date"}}
        df = pd.DataFrame({
            "price": ["120", "80"],
            "created_at": ["2024-01-01", "2024-01-05"],
        })
        validator = Validator(config)
        errors = validator.validate(df)
        assert not any("TYPE_CHECK" in e for e in errors)


class TestValidatorIntegration:
    """サンプルデータを用いた統合テスト。"""

    def test_validation_success_csv(self):
        """validation_success.csv はバリデーションに成功する。"""
        config_path = BASE_DIR / "config" / "config.yaml"
        csv_path = BASE_DIR / "sample_data" / "validation_success.csv"

        import yaml
        with open(config_path, encoding="utf-8") as f:
            config = yaml.safe_load(f)

        df = pd.read_csv(csv_path, dtype=str)
        validator = Validator(config)
        errors = validator.validate(df)

        assert len(errors) == 0, f"Expected no errors, but got: {errors}"

    def test_validation_error_csv(self):
        """validation_error.csv はバリデーションに失敗する。"""
        config_path = BASE_DIR / "config" / "config.yaml"
        csv_path = BASE_DIR / "sample_data" / "validation_error.csv"

        import yaml
        with open(config_path, encoding="utf-8") as f:
            config = yaml.safe_load(f)

        df = pd.read_csv(csv_path, dtype=str)
        validator = Validator(config)
        errors = validator.validate(df)

        assert len(errors) > 0, "Expected validation errors"
        # 必須列エラー（priceが欠けている）
        assert any("REQUIRED_COLUMNS" in e or "price" in e for e in errors)
        # 欠損値エラー（nameが空）
        assert any("NOT_NULL" in e for e in errors)
        # 重複エラー（id=1が重複）
        assert any("UNIQUE" in e for e in errors)
        # 型チェックエラー（not_a_date, 2024/13/40）
        assert any("TYPE_CHECK" in e for e in errors)
