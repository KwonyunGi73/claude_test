# Data Quality Validator

Python 기반 데이터 품질 자동 검증 시스템입니다.  
상품·회원·주문 데이터의 품질 이슈를 자동으로 탐지하고 리포트를 생성합니다.

---

## Tech Stack

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
![pandas](https://img.shields.io/badge/pandas-2.0-150458?logo=pandas)
![pytest](https://img.shields.io/badge/pytest-29%20passed-green?logo=pytest)

---

## 검증 항목

| 모듈 | 검사 내용 | 심각도 |
|------|-----------|--------|
| `null_checker` | 필수 컬럼 NULL / 빈값 탐지 | ERROR |
| `format_checker` | 이메일·전화번호·날짜 형식 검증 | ERROR |
| `range_checker` | 숫자 범위 이탈 (음수 / 최대값 초과) | ERROR / WARNING |
| `validity_checker` | 허용값 집합 외 값 탐지 (대소문자 포함) | ERROR |
| `ref_integrity` | 중복 키 / 외래키 참조 오류 / 날짜 순서 역전 | ERROR / WARNING |

---

## 프로젝트 구조

```
├── validators/
│   ├── null_checker.py
│   ├── format_checker.py
│   ├── range_checker.py
│   ├── validity_checker.py
│   └── ref_integrity.py
├── tests/
│   └── test_validators.py     # pytest 단위 테스트 29개
├── sample_data/
│   ├── products.csv           # 상품 데이터 (버그 포함 20행)
│   ├── users.csv              # 회원 데이터 (15행)
│   └── orders.csv             # 주문 데이터 (18행)
├── run_qa.py                  # 메인 실행 파일
├── tc_sheet.csv               # 테스트 케이스 문서 (29 TC)
└── TC_document.md             # TC 상세 문서
```

---

## 실행 방법

```bash
# 의존성 설치
pip install -r requirements.txt

# QA 검사 실행
python run_qa.py

# 단위 테스트 실행
python -m pytest tests/ -v
```

---

## 실행 결과 예시

```
==============================================================
  Data Quality Check Runner  |  Zenon QA Portfolio
==============================================================

==============================================================
  상품 데이터 (products.csv)
  총 20행  |  ERROR 6건  |  WARNING 3건  |  ⚠️ 품질점수 70%
==============================================================
  ❌ [행   6] [NULL          ] 필수 컬럼 'name'에 값이 없습니다 (NULL/빈값)
  ❌ [행   8] [RANGE         ] 음수 값: price = -5,000
  ❌ [행   9] [RANGE         ] 음수 값: stock = -10
  ❌ [행  16] [VALIDITY      ] 허용되지 않는 값: status = 'ACTIVE'
  ...

==============================================================
  [최종 요약]  ERROR 20건  |  WARNING 5건
==============================================================
```

---

## 테스트 결과

```
29 passed in 0.58s
```

총 29개 단위 테스트 전체 통과.  
각 validator를 독립적으로 검증하여 모듈 단위 품질을 보장합니다.

---

## 테스트 케이스

전체 TC는 [`TC_document.md`](./TC_document.md) 또는 [`tc_sheet.csv`](./tc_sheet.csv) 참고

| 분류 | TC 수 |
|------|-------|
| NULL 검사 | 5 |
| 형식 검사 (이메일 / 전화 / 날짜) | 10 |
| 범위 검사 | 4 |
| 유효값 검사 | 4 |
| 참조 무결성 | 6 |
| **합계** | **29** |
