import pandas as pd
from typing import List, Dict


def check_range(df: pd.DataFrame, rules: dict) -> List[Dict]:
    """
    rules 예시:
        {
            'price': {'min': 0, 'max': 10_000_000},
            'stock': {'min': 0},
        }
    """
    issues = []
    for col, rule in rules.items():
        if col not in df.columns:
            continue
        series = pd.to_numeric(df[col], errors='coerce')
        for idx, val in series.items():
            if pd.isna(val):
                continue
            if val < 0:
                issues.append({
                    'row': idx + 2, 'column': col, 'value': df.at[idx, col],
                    'severity': 'ERROR', 'type': 'RANGE',
                    'message': f"음수 값: {col} = {val:,.0f}"
                })
            elif 'max' in rule and val > rule['max']:
                issues.append({
                    'row': idx + 2, 'column': col, 'value': df.at[idx, col],
                    'severity': 'WARNING', 'type': 'RANGE',
                    'message': f"범위 초과: {col} = {val:,.0f} (최대 {rule['max']:,})"
                })
    return issues
