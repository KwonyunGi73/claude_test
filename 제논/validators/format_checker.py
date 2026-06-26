import re
import pandas as pd
from datetime import date
from typing import List, Dict

EMAIL_RE = re.compile(r'^[^\s@]+@[^\s@]+\.[^\s@]+$')
PHONE_RE = re.compile(r'^010-\d{4}-\d{4}$')
DATE_RE = re.compile(r'^\d{4}-\d{2}-\d{2}$')


def check_email(df: pd.DataFrame, col: str = 'email') -> List[Dict]:
    issues = []
    if col not in df.columns:
        return issues
    for idx, val in df[col].items():
        if pd.isna(val) or str(val).strip() in ('', 'nan'):
            continue
        if not EMAIL_RE.match(str(val)):
            issues.append({
                'row': idx + 2, 'column': col, 'value': val,
                'severity': 'ERROR', 'type': 'FORMAT',
                'message': f"이메일 형식 오류: '{val}'"
            })
    return issues


def check_phone(df: pd.DataFrame, col: str = 'phone') -> List[Dict]:
    issues = []
    if col not in df.columns:
        return issues
    for idx, val in df[col].items():
        if pd.isna(val) or str(val).strip() in ('', 'nan'):
            continue
        if not PHONE_RE.match(str(val)):
            issues.append({
                'row': idx + 2, 'column': col, 'value': val,
                'severity': 'ERROR', 'type': 'FORMAT',
                'message': f"전화번호 형식 오류: '{val}' (010-XXXX-XXXX 형식 필요)"
            })
    return issues


def check_date(df: pd.DataFrame, col: str, allow_future: bool = True) -> List[Dict]:
    issues = []
    if col not in df.columns:
        return issues
    today = date.today()
    for idx, val in df[col].items():
        if pd.isna(val) or str(val).strip() in ('', 'nan'):
            continue
        val_str = str(val).strip()
        if not DATE_RE.match(val_str):
            issues.append({
                'row': idx + 2, 'column': col, 'value': val,
                'severity': 'ERROR', 'type': 'FORMAT',
                'message': f"날짜 형식 오류: '{val}' (YYYY-MM-DD 형식 필요)"
            })
            continue
        y, m, d = map(int, val_str.split('-'))
        if not (1 <= m <= 12 and 1 <= d <= 31):
            issues.append({
                'row': idx + 2, 'column': col, 'value': val,
                'severity': 'ERROR', 'type': 'FORMAT',
                'message': f"날짜 값 오류: '{val}' (월 1-12, 일 1-31 범위 초과)"
            })
        elif not allow_future:
            try:
                parsed = date(y, m, d)
                if parsed > today:
                    issues.append({
                        'row': idx + 2, 'column': col, 'value': val,
                        'severity': 'ERROR', 'type': 'FORMAT',
                        'message': f"미래 날짜 오류: '{val}' (생년월일은 현재 이전이어야 함)"
                    })
            except ValueError:
                pass
    return issues
