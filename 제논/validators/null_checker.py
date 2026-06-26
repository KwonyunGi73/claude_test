import pandas as pd
from typing import List, Dict


def check_null(df: pd.DataFrame, required_cols: List[str]) -> List[Dict]:
    issues = []
    for col in required_cols:
        if col not in df.columns:
            continue
        mask = df[col].isna() | (df[col].astype(str).str.strip() == '') | (df[col].astype(str) == 'nan')
        for idx in df[mask].index:
            issues.append({
                'row': idx + 2,
                'column': col,
                'value': df.at[idx, col],
                'severity': 'ERROR',
                'type': 'NULL',
                'message': f"필수 컬럼 '{col}'에 값이 없습니다 (NULL/빈값)"
            })
    return issues
