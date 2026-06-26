import sys
from pathlib import Path
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from validators.null_checker import check_null
from validators.format_checker import check_email, check_phone, check_date
from validators.range_checker import check_range
from validators.validity_checker import check_valid_values
from validators.ref_integrity import check_duplicates, check_foreign_key, check_date_order


# ───────────────────────────── NULL CHECKER ──────────────────────────────

class TestNullChecker:
    def test_null_value_detected(self):
        df = pd.DataFrame({'name': [None, '홍길동'], 'price': ['1000', '2000']})
        issues = check_null(df, ['name'])
        assert len(issues) == 1
        assert issues[0]['severity'] == 'ERROR'
        assert issues[0]['type'] == 'NULL'

    def test_empty_string_detected(self):
        df = pd.DataFrame({'name': ['', '홍길동']})
        issues = check_null(df, ['name'])
        assert len(issues) == 1

    def test_multiple_required_cols(self):
        df = pd.DataFrame({'name': ['', '홍길동'], 'email': [None, 'a@b.com']})
        issues = check_null(df, ['name', 'email'])
        assert len(issues) == 2

    def test_valid_data_passes(self):
        df = pd.DataFrame({'name': ['홍길동', '김민지'], 'email': ['a@b.com', 'c@d.com']})
        assert check_null(df, ['name', 'email']) == []

    def test_missing_column_ignored(self):
        df = pd.DataFrame({'name': ['홍길동']})
        issues = check_null(df, ['name', 'nonexistent'])
        assert len(issues) == 0


# ─────────────────────────── FORMAT CHECKER ──────────────────────────────

class TestEmailChecker:
    def test_invalid_email_detected(self):
        df = pd.DataFrame({'email': ['invalid-email', 'good@test.com']})
        issues = check_email(df)
        assert len(issues) == 1
        assert 'invalid-email' in issues[0]['message']

    def test_double_at_email_detected(self):
        df = pd.DataFrame({'email': ['bad@@email..com', 'ok@test.com']})
        issues = check_email(df)
        assert len(issues) == 1

    def test_valid_emails_pass(self):
        df = pd.DataFrame({'email': ['hong@example.com', 'user@shop.kr']})
        assert check_email(df) == []

    def test_empty_email_skipped(self):
        df = pd.DataFrame({'email': ['', None]})
        assert check_email(df) == []


class TestPhoneChecker:
    def test_missing_hyphen_detected(self):
        df = pd.DataFrame({'phone': ['01056789012', '010-1234-5678']})
        issues = check_phone(df)
        assert len(issues) == 1

    def test_valid_phone_passes(self):
        df = pd.DataFrame({'phone': ['010-1234-5678', '010-9999-0000']})
        assert check_phone(df) == []


class TestDateChecker:
    def test_invalid_month_detected(self):
        df = pd.DataFrame({'created_at': ['2026-13-45', '2026-01-15']})
        issues = check_date(df, 'created_at')
        assert len(issues) == 1

    def test_wrong_format_detected(self):
        df = pd.DataFrame({'created_at': ['26/01/15', '2026-01-15']})
        issues = check_date(df, 'created_at')
        assert len(issues) == 1

    def test_future_birthdate_detected(self):
        df = pd.DataFrame({'birth_date': ['2030-01-01', '1990-05-20']})
        issues = check_date(df, 'birth_date', allow_future=False)
        assert len(issues) == 1

    def test_future_date_allowed_by_default(self):
        df = pd.DataFrame({'created_at': ['2099-12-31']})
        assert check_date(df, 'created_at') == []


# ─────────────────────────── RANGE CHECKER ───────────────────────────────

class TestRangeChecker:
    def test_negative_price_is_error(self):
        df = pd.DataFrame({'price': ['-5000', '39000']})
        issues = check_range(df, {'price': {'min': 0, 'max': 10_000_000}})
        assert len(issues) == 1
        assert issues[0]['severity'] == 'ERROR'

    def test_excessive_price_is_warning(self):
        df = pd.DataFrame({'price': ['12000000', '39000']})
        issues = check_range(df, {'price': {'min': 0, 'max': 10_000_000}})
        assert len(issues) == 1
        assert issues[0]['severity'] == 'WARNING'

    def test_negative_stock_detected(self):
        df = pd.DataFrame({'stock': ['-10', '50']})
        issues = check_range(df, {'stock': {'min': 0}})
        assert len(issues) == 1

    def test_valid_range_passes(self):
        df = pd.DataFrame({'price': ['39000', '59000', '79000']})
        assert check_range(df, {'price': {'min': 0, 'max': 10_000_000}}) == []


# ────────────────────────── VALIDITY CHECKER ─────────────────────────────

class TestValidityChecker:
    def test_uppercase_status_detected(self):
        df = pd.DataFrame({'status': ['ACTIVE', 'active', 'inactive']})
        issues = check_valid_values(df, {'status': ['active', 'inactive', 'soldout']})
        assert len(issues) == 1
        assert issues[0]['value'] == 'ACTIVE'

    def test_invalid_gender_detected(self):
        df = pd.DataFrame({'gender': ['X', 'M', 'F']})
        issues = check_valid_values(df, {'gender': ['M', 'F', 'N']})
        assert len(issues) == 1

    def test_invalid_grade_detected(self):
        df = pd.DataFrame({'grade': ['platinum', 'silver', 'gold']})
        issues = check_valid_values(df, {'grade': ['bronze', 'silver', 'gold', 'vip']})
        assert len(issues) == 1

    def test_valid_values_pass(self):
        df = pd.DataFrame({'grade': ['bronze', 'silver', 'gold', 'vip']})
        assert check_valid_values(df, {'grade': ['bronze', 'silver', 'gold', 'vip']}) == []


# ─────────────────────────── REF INTEGRITY ───────────────────────────────

class TestRefIntegrity:
    def test_duplicate_id_detected(self):
        df = pd.DataFrame({'id': ['1', '2', '7', '7', '3']})
        issues = check_duplicates(df, 'id')
        assert len(issues) == 2
        assert all(i['severity'] == 'WARNING' for i in issues)

    def test_no_duplicate_passes(self):
        df = pd.DataFrame({'id': ['1', '2', '3']})
        assert check_duplicates(df, 'id') == []

    def test_foreign_key_violation_detected(self):
        orders = pd.DataFrame({'user_id': ['1001', '9999', '1002']})
        users = pd.DataFrame({'user_id': ['1001', '1002', '1003']})
        issues = check_foreign_key(orders, 'user_id', users, 'user_id')
        assert len(issues) == 1
        assert issues[0]['value'] == '9999'

    def test_valid_foreign_keys_pass(self):
        orders = pd.DataFrame({'user_id': ['1001', '1002']})
        users = pd.DataFrame({'user_id': ['1001', '1002', '1003']})
        assert check_foreign_key(orders, 'user_id', users, 'user_id') == []

    def test_delivery_before_order_detected(self):
        df = pd.DataFrame({
            'order_date': ['2026-06-08', '2026-06-01'],
            'delivery_date': ['2026-06-05', '2026-06-03']
        })
        issues = check_date_order(df, 'order_date', 'delivery_date')
        assert len(issues) == 1

    def test_null_delivery_date_skipped(self):
        df = pd.DataFrame({
            'order_date': ['2026-06-08'],
            'delivery_date': ['']
        })
        assert check_date_order(df, 'order_date', 'delivery_date') == []
