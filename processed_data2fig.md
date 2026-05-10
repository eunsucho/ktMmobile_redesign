전처리 데이터 활용 가이드 (plans_processed.json)

이 가이드는 preprocess_final.py를 통해 생성된 데이터를 피그마 및 프런트엔드에서 어떻게 매핑하여 사용할 수 있는지 설명합니다.

1. 데이터 구조 명세

전처리된 데이터는 143개의 개별 요금제가 아닌, 약 25~30개의 '요금제 패밀리' 리스트로 구성됩니다.

필드명

타입

설명

familyName

String

요금제 카드의 메인 타이틀 (예: "모두다 맘껏 7GB+")

price

Number

프로모션 적용 최종 월 요금 (숫자형)

dataRaw

String

데이터 제공량 원문 (예: "7GB+최대1Mbps")

rangeId

Enum

1차 분기 구간 (RANGE_1_6, RANGE_7_10 등)

isUnlimited

Boolean

2차 분기 기준 (무제한 여부)

variants

Array

해당 스펙 내 제휴 혜택 리스트 (쿠팡, 네이버페이 등)

2. 프런트엔드 렌더링 로직 (React/Vue)

Step 1: 탭(Tab) 및 섹션 필터링

rangeId를 사용하여 화면의 큰 탭을 구성하고, 그 안에서 isUnlimited 값을 기준으로 섹션을 나눕니다.

// 7-10GB 구간의 무제한 요금제만 필터링
const subList = plans.filter(p => p.rangeId === 'RANGE_7_10' && p.isUnlimited === true);


Step 2: 카드 컴포넌트 매핑

하나의 familyName 객체는 피그마의 요금제 카드 하나와 1:1 매핑됩니다.

카드 제목: {familyName}

월 요금: 월 {price.toLocaleString()}원

혜택 배지: variants.length가 1보다 크면 "혜택 {variants.length}종 선택 가능" 배지 노출

혜택 선택기: variants 배열을 맵핑하여 하단 칩(Chip)이나 드롭다운 생성

3. 피그마(Figma) 연동 팁

오토 레이아웃: rangeId별로 섹션을 나누고, 그 안에서 isUnlimited 여부에 따라 '무제한 섹션'과 '일반 섹션' 프레임을 구분하세요.

베리에이션 처리: 7GB+ 구간처럼 변종이 많은 카드는 variants에 들어있는 제휴사 로고(쿠팡, 네이버 등)를 카드 하단에 작은 아이콘 리스트로 노출하도록 디자인하면 시각적 풍부함이 살아납니다.

데이터 바인딩: 피그마 플러그인 사용 시 title, price, data 필드를 레이어 이름과 일치시키면 143개 데이터를 일일이 복사할 필요 없이 자동으로 카드가 생성됩니다.

4. 요약

이 전처리 로직을 통하면 7GB+ 요금제 27개가 하나의 "모두다 맘껏 7GB+" 패밀리 카드로 통합되어 사용자에게 훨씬 간결한 선택지를 제공하게 됩니다.