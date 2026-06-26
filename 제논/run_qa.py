import pandas as pd
from pathlib import Path
from typing import List, Dict

from validators.null_checker import check_null
from validators.format_checker import check_email, check_phone, check_date
from validators.range_checker import check_range
from validators.validity_checker import check_valid_values
from validators.ref_integrity import check_duplicates, check_foreign_key, check_date_order

DATA_DIR = Path(__file__).parent / 'sample_data'


def load_data():
    products = pd.read_csv(DATA_DIR / 'products.csv', dtype=str, keep_default_na=False)
    users = pd.read_csv(DATA_DIR / 'users.csv', dtype=str, keep_default_na=False)
    orders = pd.read_csv(DATA_DIR / 'orders.csv', dtype=str, keep_default_na=False)
    return products, users, orders


def run_product_checks(df: pd.DataFrame) -> List[Dict]:
    issues = []
    issues += check_null(df, ['id', 'name', 'category', 'price'])
    issues += check_duplicates(df, 'id')
    issues += check_range(df, {'price': {'min': 0, 'max': 10_000_000}, 'stock': {'min': 0}})
    issues += check_valid_values(df, {
        'status': ['active', 'inactive', 'soldout'],
        'category': ['상의', '하의', '원피스', '스커트', '아우터']
    })
    issues += check_date(df, 'created_at')
    return issues


def run_user_checks(df: pd.DataFrame) -> List[Dict]:
    issues = []
    issues += check_null(df, ['user_id', 'name', 'email'])
    issues += check_duplicates(df, 'email')
    issues += check_email(df)
    issues += check_phone(df)
    issues += check_date(df, 'birth_date', allow_future=False)
    issues += check_valid_values(df, {
        'gender': ['M', 'F', 'N'],
        'grade': ['bronze', 'silver', 'gold', 'vip']
    })
    return issues


def run_order_checks(df: pd.DataFrame, products_df: pd.DataFrame, users_df: pd.DataFrame) -> List[Dict]:
    issues = []
    issues += check_null(df, ['order_id', 'user_id', 'product_id', 'amount'])
    issues += check_duplicates(df, 'order_id')
    issues += check_range(df, {'amount': {'min': 0}})
    issues += check_valid_values(df, {
        'status': ['pending', 'paid', 'shipping', 'delivered', 'cancelled']
    })
    issues += check_foreign_key(df, 'user_id', users_df, 'user_id')
    issues += check_foreign_key(df, 'product_id', products_df, 'id')
    issues += check_date_order(df, 'order_date', 'delivery_date')
    return issues


def calc_score(df: pd.DataFrame, issues: List[Dict]) -> int:
    errors = sum(1 for i in issues if i['severity'] == 'ERROR')
    return max(0, round((1 - errors / max(len(df), 1)) * 100))


def print_report(name: str, df: pd.DataFrame, issues: List[Dict]) -> None:
    errors = [i for i in issues if i['severity'] == 'ERROR']
    warnings = [i for i in issues if i['severity'] == 'WARNING']
    score = calc_score(df, issues)
    score_icon = '✅' if score >= 90 else '⚠️' if score >= 70 else '❌'

    print(f"\n{'=' * 62}")
    print(f"  {name}")
    print(f"  총 {len(df)}행  |  ERROR {len(errors)}건  |  WARNING {len(warnings)}건  |  {score_icon} 품질점수 {score}%")
    print(f"{'=' * 62}")

    if not issues:
        print("  이슈 없음 — 완벽한 데이터입니다.")
        return

    for issue in issues:
        icon = '❌' if issue['severity'] == 'ERROR' else '⚠️ '
        print(f"  {icon} [행 {issue['row']:>3}] [{issue['type']:<14}] {issue['message']}")


def main():
    print("=" * 62)
    print("  Data Quality Check Runner  |  Zenon QA Portfolio")
    print("=" * 62)

    products, users, orders = load_data()

    p_issues = run_product_checks(products)
    u_issues = run_user_checks(users)
    o_issues = run_order_checks(orders, products, users)

    print_report("상품 데이터 (products.csv)", products, p_issues)
    print_report("회원 데이터 (users.csv)", users, u_issues)
    print_report("주문 데이터 (orders.csv)", orders, o_issues)

    total_errors = sum(1 for i in p_issues + u_issues + o_issues if i['severity'] == 'ERROR')
    total_warnings = sum(1 for i in p_issues + u_issues + o_issues if i['severity'] == 'WARNING')

    print(f"\n{'=' * 62}")
    print(f"  [최종 요약]  ERROR {total_errors}건  |  WARNING {total_warnings}건")
    print(f"{'=' * 62}\n")


if __name__ == '__main__':
    main()
