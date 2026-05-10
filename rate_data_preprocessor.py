import json
import re
import os

def preprocess_ktm_plans(input_path, output_path):
    """
    KTM 모바일 원본 데이터를 5단계 용량 구간 및 무제한 여부로 분류하고 
    중복 요금제를 패밀리 단위로 묶어주는 전처리 함수
    """
    if not os.path.exists(input_path):
        print(f"파일을 찾을 수 없습니다: {input_path}")
        return

    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    all_plans = []
    for category in data.get("categories", []):
        all_plans.extend(category.get("plans", []))

    # 결과를 담을 딕셔너리 (키: 패밀리 유니크 키)
    processed_families = {}

    for plan in all_plans:
        # 1. 기초 데이터 정제 (None 데이터 방어 코드 추가)
        name_raw = plan.get("name") or ""
        # 패밀리명 추출: "모두다 맘껏 7GB+(쿠팡...)" -> "모두다 맘껏 7GB+"
        family_name = name_raw.split('(')[0].strip()
        
        data_raw = plan.get("data") or ""
        # 숫자 용량 추출 (GB 기준)
        base_val = 0.0
        match = re.search(r'(\d+(\.\d+)?)', data_raw)
        if match:
            base_val = float(match.group(1))
            if 'MB' in data_raw:
                base_val = base_val / 1024

        price_raw = plan.get("price_promotion_vat") or plan.get("price_monthly_vat") or "0"
        price = int(str(price_raw).replace(',', '').split('.')[0])

        # 2. 1차 분기: 용량 구간 (사용자 정의 기준)
        range_id = "UNKNOWN"
        if base_val < 1.0:
            range_id = "BELOW_1GB"
        elif 1.0 <= base_val <= 6.9:
            range_id = "RANGE_1_6"
        elif 7.0 <= base_val <= 10.9:
            range_id = "RANGE_7_10"
        elif 11.0 <= base_val <= 50.9:
            range_id = "RANGE_11_50"
        elif 51.0 <= base_val <= 99.9:
            range_id = "RANGE_51_99"
        elif base_val >= 100.0:
            range_id = "RANGE_100_PLUS"

        # 3. 2차 분기: 무제한 여부
        # '+', '최대', '무제한' 키워드가 있으면 무제한으로 간주
        is_unlimited = '+' in data_raw or '최대' in data_raw or '무제한' in data_raw

        # 4. 패밀리 그룹화 (이름 + 용량문구 + 가격 + 무제한여부)
        # 혜택만 다르고 스펙이 같은 것들을 하나로 묶기 위한 키
        family_key = f"{family_name}_{data_raw}_{price}_{is_unlimited}"

        if family_key not in processed_families:
            processed_families[family_key] = {
                "familyName": family_name,
                "price": price,
                "dataRaw": data_raw,
                "dataVolume": base_val,
                "rangeId": range_id,
                "isUnlimited": is_unlimited,
                "variants": []
            }

        # 5. 변종(Variants) 데이터 추가 (제휴 혜택 등)
        benefit_match = re.search(r'\(([^)]+)\)', name_raw)
        benefit_label = benefit_match.group(1) if benefit_match else "기본형"
        
        variant = {
            "planCode": plan.get("plan_code"),
            "benefitLabel": benefit_label,
            "description": plan.get("description"),
            "giftTotalValue": plan.get("gift_total_value", 0),
            "specificBenefits": plan.get("benefits", [])
        }
        
        # 중복 방지 (동일 플랜코드 제외)
        if not any(v['planCode'] == variant['planCode'] for v in processed_families[family_key]["variants"]):
            processed_families[family_key]["variants"].append(variant)

    # 리스트로 변환하여 저장
    result = list(processed_families.values())
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"전처리 완료: {len(result)}개의 요금제 패밀리 생성됨.")

if __name__ == "__main__":
    preprocess_ktm_plans("ktm_mobile_plans.json", "plans_processed.json")