import pandas as pd
from typing import List, Dict


def check_duplicates(df: pd.DataFrame, unique_col: str) -> List[Dict]:
    issues = []
    if unique_col not in df.columns:
        return issues
    dup_mask = df.duplicated(subset=[unique_col], keep=False)
    for idx in df[dup_mask].index:
        val = df.at[idx, unique_col]
        issues.append({
            'row': idx + 2, 'column': unique_col, 'value': val,
            'severity': 'WARNING', 'type': 'DUPLICATE',
            'message': f"중복 값: {unique_col} = '{val}'"
        })
    return issues


def check_foreign_key(df: pd.DataFrame, fk_col: str,
                       ref_df: pd.DataFrame, ref_col: str) -> List[Dict]:
    issues = []
    if fk_col not in df.columns or ref_col not in ref_df.columns:
        return issues
    ref_values = set(ref_df[ref_col].dropna().astype(str))
    for idx, val in df[fk_col].items():
        if pd.isna(val) or str(val).strip() in ('', 'nan'):
            continue
        if str(val) not in ref_values:
            issues.append({
                'row': idx + 2, 'column': fk_col, 'value': val,
                'severity': 'ERROR', 'type': 'REF_INTEGRITY',
                'message': f"참조 오류: {fk_col} = '{val}' (참조 대상이 존재하지 않음)"
            })
    return issues


def check_date_order(df: pd.DataFrame, start_col: str, end_col: str) -> List[Dict]:
    issues = []
    if start_col not in df.columns or end_col not in df.columns:
        return issues
    for idx, row in df.iterrows():
        start = str(row[start_col]).strip()
        end = str(row[end_col]).strip()
        if start in ('', 'nan') or end in ('', 'nan'):
            continue
        if end < start:
            issues.append({
                'row': idx + 2, 'column': end_col, 'value': end,
                'severity': 'ERROR', 'type': 'REF_INTEGRITY',
                'message': f"날짜 순서 오류: {end_col}({end}) 이 {start_col}({start}) 보다 이전"
            })
    return issues
