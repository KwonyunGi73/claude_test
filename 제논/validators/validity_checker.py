import pandas as pd
from typing import List, Dict


def check_valid_values(df: pd.DataFrame, rules: dict) -> List[Dict]:
    """
    rules 예시:
        {
            'status': ['active', 'inactive', 'soldout'],
            'category': ['상의', '하의', '원피스', '스커트', '아우터'],
        }
    """
    issues = []
    for col, allowed in rules.items():
        if col not in df.columns:
            continue
        for idx, val in df[col].items():
            if pd.isna(val) or str(val).strip() in ('', 'nan'):
                continue
            if str(val) not in allowed:
                issues.append({
                    'row': idx + 2, 'column': col, 'value': val,
                    'severity': 'ERROR', 'type': 'VALIDITY',
                    'message': f"허용되지 않는 값: {col} = '{val}' (허용값: {', '.join(allowed)})"
                })
    return issues
