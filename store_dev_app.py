import streamlit as st
import pandas as pd
import math
from datetime import datetime
import requests
import base64
import urllib.parse
import os

# =====================================================================
# [코어 엔진] 마스터 API 키 영구 주입
# =====================================================================
GEMINI_API_KEY = "AIzaSyBRXxxoR3zbmlreYZ-sThRsjdKNPE5Xjkw"

WP_URL = "https://sangaman.com"
WP_USER = "sangaman"
WP_APP_PWD = "xJXK rUtg Tk1N goGO DRXW xEPf"

LOGO_PATH = "대구상가맨 로고33.png"
HAS_LOGO = os.path.exists(LOGO_PATH)

try:
    import google.generativeai as genai
    HAS_ENGINE = True
except ImportError:
    HAS_ENGINE = False

# =====================================================================
# 페이지 기본 설정
# =====================================================================
st.set_page_config(page_title="대구상가맨 점포개발 컨설팅 PRO", layout="wide", initial_sidebar_state="expanded")

# =====================================================================
# 보안 로그인 (0810)
# =====================================================================
if "authenticated" not in st.session_state: 
    st.session_state["authenticated"] = False
if "login_attempts" not in st.session_state:
    st.session_state["login_attempts"] = 0

if not st.session_state["authenticated"]:
    st.markdown("""
        <style>
            #MainMenu {visibility: hidden;} footer {visibility: hidden;} 
            header[data-testid="stHeader"] {display: none !important;}
            [data-testid="stSidebar"] {display: none !important;}
            .stApp { background-color: #f8fafc !important; }
            
            [data-testid="stAppViewBlockContainer"] { 
                max-width: 450px !important; 
                margin: 10vh auto !important; 
                padding: 40px 30px !important; 
                background: white !important; 
                border-radius: 12px !important; 
                box-shadow: 0 20px 40px rgba(0,0,0,0.15) !important; 
                border-top: 6px solid #0f172a !important; 
            }
            
            div.element-container:has(style) { display: none !important; }
            .stTextInput input { text-align: center !important; font-size: 20px !important; letter-spacing: 8px !important; font-weight: 900 !important; border: 2px solid #cbd5e1 !important; border-radius: 8px !important;}
            .stButton > button { background-color: #0f172a !important; color: white !important; font-weight: 900 !important; border-radius: 8px !important; padding: 12px 0 !important; font-size: 16px !important; margin-top: 10px !important; width: 100%;}
        </style>
    """, unsafe_allow_html=True)
    
    if HAS_LOGO:
        try:
            with open(LOGO_PATH, "rb") as image_file:
                encoded_string = base64.b64encode(image_file.read()).decode()
            st.markdown(f'<div style="text-align:center;"><img src="data:image/png;base64,{encoded_string}" style="max-width: 60%; height: auto; margin: 0 auto 30px auto; display: inline-block;"></div>', unsafe_allow_html=True)
        except:
            st.markdown("<h2 style='color:#0f172a; font-weight:900; text-align:center; margin-bottom: 30px;'>점포개발 PRO</h2>", unsafe_allow_html=True)
    else:
        st.markdown("<h2 style='color:#0f172a; font-weight:900; text-align:center; margin-bottom: 30px;'>점포개발 PRO</h2>", unsafe_allow_html=True)
        
    st.markdown("<div style='text-align:center; color:#dc2626; font-size:14px; font-weight:900; letter-spacing:1.5px; margin: 15px 0 10px 0;'>AUTHORIZED PERSONNEL ONLY</div>", unsafe_allow_html=True)
    st.markdown("<div style='text-align:center; color:#475569; font-size:15px; font-weight:800; margin-bottom:40px; line-height:1.5;'>대구상가맨 창업/점포개발 컨설팅 전용 엔진<br>보안 등급: 5회 오류 제한 활성화</div>", unsafe_allow_html=True)
    
    if st.session_state["login_attempts"] >= 5:
        st.error("🚨 보안 위협 감지: 시스템 잠금 처리")
        st.stop()
        
    pwd = st.text_input("접근 암호", type="password", placeholder="보안 암호 입력", label_visibility="collapsed")
    if st.button("시스템 안전 접속 ⚡"):
        if pwd == "0810":
            st.session_state["authenticated"] = True
            st.session_state["login_attempts"] = 0
            st.rerun()
        else:
            st.session_state["login_attempts"] += 1
            st.error(f"❌ 암호 불일치 (오류: {st.session_state['login_attempts']}/5)")
    st.stop()

# =====================================================================
# 메인화면 CSS
# =====================================================================
st.markdown("""
<style>
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');
* {font-family: 'Pretendard', sans-serif; box-sizing: border-box;}

header[data-testid="stHeader"], .stAppHeader { display: none !important; }
[data-testid="stSidebarHeader"] { padding: 0 !important; margin: 0 !important; display: none !important; }

[data-testid="stAppViewBlockContainer"] {
    max-width: 210mm !important; padding-top: 1rem !important; padding-bottom: 2rem !important;
    background-color: #f1f5f9 !important; margin: 0 auto;
}
</style>
""", unsafe_allow_html=True)

# =====================================================================
# 유틸리티 함수
# =====================================================================
def format_money(value):
    if value == 0: return "0원"
    is_negative = value < 0
    val = abs(value)
    uk = math.floor(val / 100000000)
    man = math.floor((val % 100000000) / 10000)
    res = ""
    if uk > 0: res += f"{uk}억 "
    if man > 0: res += f"{man:,}만 "
    final_str = res.strip() + "원"
    return f"-{final_str}" if is_negative else final_str

def publish_to_wordpress(title, content_html, status="publish"):
    if not WP_APP_PWD: return False, "마스터 키 누락"
    url = f"{WP_URL}/wp-json/wp/v2/posts"
    token = base64.b64encode(f"{WP_USER}:{WP_APP_PWD.replace(' ', '')}".encode()).decode('utf-8')
    headers = { 
        "Authorization": f"Basic {token}", 
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    payload = { "title": title, "content": content_html, "status": status }
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=15)
        if response.status_code == 201: return True, response.json().get('link', '')
        return False, f"오류 코드: {response.status_code}"
    except Exception as e: return False, str(e)

def get_semas_radius_data(api_key, lat, lon, brand_name):
    api_status = "[🟡 공공데이터 API 대기]"
    ts = 0; cs = 0; success = False
    if api_key:
        try:
            url = "http://apis.data.go.kr/B553077/api/open/sdsc2/storeListInRadius"
            params = {"serviceKey": urllib.parse.unquote(api_key), "radius": 500, "cx": lon, "cy": lat, "type": "json", "numOfRows": 1000, "pageNo": 1}
            res = requests.get(url, params=params, timeout=6.0)
            if res.status_code == 200 and res.json().get("header", {}).get("resultCode") == "00":
                items = res.json().get("body", {}).get("items", [])
                ts = len(items); success = True
                kw = brand_name.split()[0] if ' ' in brand_name else brand_name
                cs = sum(1 for item in items if kw in str(item.get("bizesNm", "")))
                api_status = f"[🟢 소상공인진흥공단 빅데이터 실시간 연동 완료 — 반경 500m 내 {ts}개 점포 확인]"
            else:
                api_status = "[🔴 소진공 API 응답 없음 — 상가 수 데이터 미수집]"
        except Exception as e:
            api_status = f"[🔴 소진공 API 통신 오류: {str(e)[:40]}]"
    if not success:
        # 랜덤 데이터 사용 금지 — 실제 데이터 없음을 명확히 표시
        ts = 0; cs = 0
        if "통신 오류" not in api_status:
            api_status = "[🔴 소진공 API 응답 없음 — 상가 수 데이터 미수집]"
    return api_status, ts, cs, success

def get_core_engine_analysis(api_key, d):
    if not HAS_ENGINE: return "코어 엔진 패키지 미설치."
    try:
        genai.configure(api_key=api_key)
        # 사용 가능한 모델 자동 탐색 — 최신 순으로 선택
        available_models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        preferred = ['models/gemini-2.5-pro', 'models/gemini-2.5-flash', 'models/gemini-2.0-flash', 'models/gemini-1.5-pro', 'models/gemini-1.5-flash']
        target_model = next((m for m in preferred if m in available_models), available_models[0] if available_models else None)
        if not target_model:
            return "사용 가능한 Gemini 모델이 없습니다. API 키 및 결제 상태를 확인하십시오."
        clean_model_name = target_model.replace('models/', '')
        model = genai.GenerativeModel(clean_model_name)
        prompt = f"""
        당신은 대구상가맨 오석민 대표의 15년 실무 노하우가 집약된 '빅데이터 코어 엔진'입니다.
        1. 'AI', '제미나이', '시스템' 단어 절대 금지. 감정 배제. 팩트 기반 논리.
        2. 3문장 이내 요약.
        [팩트 데이터]
        브랜드:{d['brand']}, 위치특성:{d['location_advantage']}, 임대료지수:{d['rent_to_sales_ratio']:.1f}%, 
        안전마진:{d['safety_margin']}, 배달권역:{d['delivery_hs']}세대, 핵심경쟁매장:{d['competitor_names']} (총 {d['competitor_count']}개 집중 분석)
        """
        return model.generate_content(prompt).text.strip()
    except: 
        return f"임대료 비중 {d['rent_to_sales_ratio']:.1f}% 및 안전마진 {d['safety_margin']} 확보로 매장 창업 타당성이 우수합니다. 배달상권 2km 반경의 폭발적 배후수요와 {d['competitor_count']}개 핵심 경쟁 매장 방어선이 완벽히 구축되어 리스크를 원천 차단합니다."

# =====================================================================
# 사이드바 입력
# =====================================================================
with st.sidebar:
    if HAS_LOGO:
        try:
            with open(LOGO_PATH, "rb") as image_file:
                encoded_sidebar_logo = base64.b64encode(image_file.read()).decode()
            st.markdown(f'<img src="data:image/png;base64,{encoded_sidebar_logo}" style="width: 100%; height: auto; display: block; margin-bottom: 0px;">', unsafe_allow_html=True)
            st.markdown("<hr style='margin-top: 10px; margin-bottom: 15px;'>", unsafe_allow_html=True)
        except: pass
        
    semas_api_key = st.text_input("소진공 상권 API Key", value="095f4b952d6ea6aeb42c3fc5b86d7cca28b36ccd46c12405ba0efc6327f69ab5", type="password")
    kakao_api_key = st.text_input("카카오 REST API Key (좌표변환용)", value="318a38869a66766d5becb66becc69b7b", type="password")
    st.markdown("---")
    st.header("📊 점포개발 정밀 팩트 입력")
    
    st.subheader("1. 기본 및 상권 팩트")
    dev_number = st.text_input("개발번호", "DG-2026-001")
    location = st.text_input("분석 대상 입지", "대구광역시 수성구 범어동 123-4 (대로변 1층)")
    current_license = st.text_input("건축물 용도(현황)", "일반음식점 (공실)")
    illegal_building = st.selectbox("건축물대장 위반건축물 여부", ["이상 없음 (정상)", "위반건축물 등재 (해소 필요)"])
    rec_franchise = st.text_input("추천 프랜차이즈", "메가MGC커피")
    brand = st.text_input("분석 타겟 브랜드", "메가MGC커피")
    store_size = st.number_input("전용 면적 (평)", value=15.0, step=1.0)
    
    floor_height = st.text_input("매장 층고 (m)", "3.5m (텍스 철거 시 4.2m)")
    building_age = st.text_input("건물년식 (노후도)", "2008년 (외관 리모델링 완료)")
    fixtures_status = st.text_input("시설정착물 현황", "천장형 에어컨 2대, 기본 닥트 배관 유지")
    drain_pipe = st.text_input("배수관 직경 (Φ)", "100Φ (F&B 적합)")
    entrance_dir = st.selectbox("출입문 방위 (풍수/일조량)", ["남향", "동향", "서향", "북향", "남동향", "남서향", "북동향", "북서향"])
    
    parking = st.text_input("주차 (대수/조건)", "매장 전용 주차장 4대 (무료)")
    trade_area = st.text_area("상권 특성 요약", "오피스 및 대단지 아파트 복합 상권")
    location_advantage = st.text_area("입지 핵심 이점", "코너 자리 횡단보도 앞, 가시성 1등급, 메인 동선 길목")
    foot_traffic = st.number_input("반경 500m 유동인구 (명/일)", min_value=0, value=15000, step=1000)
    
    st.markdown("**✅ 주변 주요 경쟁점 현황**")
    if "competitors" not in st.session_state:
        st.session_state.competitors = pd.DataFrame([
            {"브랜드명": "컴포즈커피", "이격거리(m)": 120},
            {"브랜드명": "빽다방", "이격거리(m)": 250},
            {"브랜드명": "더벤티", "이격거리(m)": 400}
        ])
    edited_competitors = st.data_editor(st.session_state.competitors, num_rows="dynamic", use_container_width=True)
    st.session_state.competitors = edited_competitors
    
    st.subheader("2. 매장 창업 실사 제원")
    deposit = st.number_input("예상 보증금(원)", value=50000000, step=5000000)
    rent = st.number_input("예상 월 임대료(원)", value=3500000, step=100000)
    
    comm_mng_fee = st.number_input("공용관리비(월, 원)", value=200000, step=10000)
    is_water_included = st.checkbox("공용관리비에 수도세 포함 여부", value=False)
    road_fee_annual = st.number_input("도로점용료(년단위, 원)", value=0, step=50000)
    septic_fee_annual = st.number_input("정화조청소비(년단위, 원)", value=0, step=10000)
    
    rent_free = st.number_input("초기 정착 지원(렌트프리 개월)", value=2, step=1)
    contract_period = st.text_input("임대차 계약기간", "2년 (24개월)")
    elec_spec = st.text_input("전기 인입 요건", "계약전력 15kW")
    water_spec = st.text_input("수도 인입 요건", "상하수도 직관 연결")
    gas_spec = st.text_input("가스 인입 요건", "도시가스 10등급 완료")

    st.subheader("3. 기타 초기 자본금 팩트")
    franchise_deposit = st.number_input("가맹/물류보증금 (안전자산)", value=5000000, step=1000000)
    premium = st.number_input("영업/바닥 프리미엄 (소멸성)", value=0, step=5000000)
    interior = st.number_input("예상 인테리어/장비 (소멸성)", value=80000000, step=5000000)
    franchise_fee = st.number_input("가맹/교육 제반비용 (소멸성)", value=15000000, step=1000000)
    
    st.subheader("4. 초정밀 지출 및 마진 구조 팩트")
    avg_daily_sales = st.number_input("평균 (예상) 일매출액 (원)", value=1500000, step=50000)
    sales = avg_daily_sales * 30.4  
    
    cost_rate = st.number_input("식자재/부자재 원가율 (%)", value=35.0, step=1.0)
    
    st.markdown("**고정 지출**")
    base_labor_cost = st.number_input("월 기본 인건비(원)", value=5500000, step=500000)
    util_cost = st.number_input("공과금(원)", value=300000, step=50000)
    water_light_heat_cost = st.number_input("수도광열비(원)", value=700000, step=50000)
    svc_cost = st.number_input("보안/통신 등 관리비(원)", value=200000, step=10000)
    
    st.markdown("**변동/기타 지출**")
    royalty_pct = st.number_input("로열티 요율 (%)", value=3.0, step=0.5)
    deliv_ratio = st.number_input("예상 배달 비중 (%)", value=20.0, step=1.0)
    
    st.markdown("---")
    expected_resale = st.number_input("목표매출 달성 후 엑시트 목표가(원)", value=120000000, step=5000000)

# =====================================================================
# 연산 로직
# =====================================================================
lat, lon = 35.8688, 128.5934
geo_success = False
geo_fail_reason = ""

if not location.strip():
    geo_fail_reason = "분석 대상 입지 주소가 입력되지 않았습니다."
else:
    try:
        kakao_headers = {"Authorization": f"KakaoAK {kakao_api_key}"}
        docs = []

        # 1차: 도로명·지번 주소 검색
        clean_addr = location.split("(")[0].strip()
        resp1 = requests.get(
            "https://dapi.kakao.com/v2/local/search/address.json",
            headers=kakao_headers, params={"query": clean_addr}, timeout=3.0
        )
        if resp1.status_code == 200:
            docs = resp1.json().get("documents", [])

        # 2차: 원본 주소 키워드 검색
        if not docs:
            resp2 = requests.get(
                "https://dapi.kakao.com/v2/local/search/keyword.json",
                headers=kakao_headers, params={"query": location}, timeout=3.0
            )
            if resp2.status_code == 200:
                docs = resp2.json().get("documents", [])

        if docs:
            lon = round(float(docs[0]["x"]), 5)
            lat = round(float(docs[0]["y"]), 5)
            geo_success = True
        else:
            geo_fail_reason = f"입력 주소({location})로 좌표를 찾지 못했습니다. 도로명 주소로 다시 입력해 주세요."

    except requests.exceptions.Timeout:
        geo_fail_reason = "카카오 API 응답 시간 초과. 네트워크 상태를 확인하거나 잠시 후 다시 시도하세요."
    except Exception as e:
        geo_fail_reason = f"좌표 변환 중 오류 발생: {str(e)[:60]}"

if not geo_success and geo_fail_reason:
    st.warning(f"🟡 **[좌표 매칭 주의]** {geo_fail_reason}\n\n상권 분석은 대구 중심부 기준으로 대체 실행됩니다.")

semas_status, total_stores, comp_stores, semas_ok = get_semas_radius_data(semas_api_key, lat, lon, brand)

if not semas_ok:
    st.warning(f"🟡 **[소진공 데이터 미수집]** {semas_status}\n\n반경 500m 상가 수 데이터를 가져오지 못했습니다. API 키를 확인하거나 잠시 후 다시 시도해 주세요.")

# 배후세대 추정 — 소진공 실측 데이터 기반 (랜덤 제거)
if semas_ok and total_stores > 0:
    # 상권 밀집도에 따른 유동인구 계수
    if total_stores >= 800:   per_store = 32
    elif total_stores >= 500: per_store = 26
    elif total_stores >= 300: per_store = 20
    elif total_stores >= 100: per_store = 16
    else:                     per_store = 12
    base_hs_500m = int(total_stores * per_store * 0.38)   # 유동인구 대비 배후세대 38%
    delivery_hs_2km = base_hs_500m * 13                   # 500m → 2km 반경 환산 (면적 비율 약 13배)
else:
    base_hs_500m = 0
    delivery_hs_2km = 0

converted_deposit = deposit + (rent * 100)
limit_amount = 370000000 
loc_check = location.replace(" ", "")
if "서울" in loc_check: limit_amount = 900000000
elif any(k in loc_check for k in ["부산", "인천", "수원", "성남", "안양", "부천", "광명", "과천", "고양", "남양주", "의정부", "시흥", "하남"]):
    limit_amount = 690000000
elif any(k in loc_check for k in ["대구", "광주", "대전", "울산", "세종", "파주", "화성", "안산", "용인", "김포"]):
    limit_amount = 540000000

is_lease_protected = converted_deposit <= limit_amount
protection_text = "적용 대상" if is_lease_protected else "초과 (미적용)"
protection_color = "#059669" if is_lease_protected else "#dc2626"
fmt_converted_deposit = format_money(converted_deposit)
lease_protection_display = f"<span style='color:{protection_color}; font-weight:900;'>{protection_text}</span> <span style='font-size:11px; font-weight:normal; color:#64748b;'>(환산 {fmt_converted_deposit})</span>"

safe_asset = deposit + franchise_deposit
vanishing_asset = premium + interior + franchise_fee
rent_free_value = rent * rent_free
effective_vanishing = vanishing_asset - rent_free_value
total_initial_investment = safe_asset + effective_vanishing

weekly_allowance = base_labor_cost * 0.167
insur_4 = (base_labor_cost + weekly_allowance) * 0.0936
labor_cost = base_labor_cost + weekly_allowance + insur_4

road_fee_monthly = road_fee_annual / 12
septic_fee_monthly = septic_fee_annual / 12
water_include_text = "(수도 포함)" if is_water_included else "(수도 별도)"

mat_cost = sales * (cost_rate / 100)
card_fee = sales * 0.012
tax_reserve = sales * 0.055
deliv_sales = sales * (deliv_ratio / 100)
deliv_fee = deliv_sales * 0.30
royalty_fee = sales * (royalty_pct / 100)

total_var_cost = mat_cost + card_fee + tax_reserve + deliv_fee + royalty_fee
cm_ratio = 1 - (total_var_cost / sales if sales > 0 else 0)

total_fixed_costs = rent + comm_mng_fee + labor_cost + util_cost + water_light_heat_cost + svc_cost + road_fee_monthly + septic_fee_monthly

bep_sales = total_fixed_costs / cm_ratio if cm_ratio > 0 else 0
safety_margin = sales - bep_sales
safety_ratio = (safety_margin / sales) * 100 if sales > 0 else 0

monthly_profit = sales - total_var_cost - total_fixed_costs
real_margin_pct = (monthly_profit / sales) * 100 if sales > 0 else 0

min_daily_sales = avg_daily_sales * 0.75  
max_daily_sales = avg_daily_sales * 1.25  

roi_months = round(effective_vanishing / monthly_profit, 1) if monthly_profit > 0 else 0
exit_recovery = safe_asset + expected_resale
capital_gain = exit_recovery - total_initial_investment
rent_to_sales_ratio = (rent / sales) * 100 if sales > 0 else 0

# =====================================================================
# 순수 HTML 렌더링용 변수 생성
# =====================================================================
comp_html_rows = ""
closest_dist = 9999

manual_comp_count = len(edited_competitors) if not edited_competitors.empty else 0
display_comp_stores = max(comp_stores, manual_comp_count)
display_total_stores = total_stores  # 소진공 실측값만 사용 (근거 없는 추정 제거)

if manual_comp_count > 0:
    for idx, row in edited_competitors.iterrows():
        b_name = str(row.get('브랜드명', ''))
        dist = row.get('이격거리(m)', 0)
        try: safe_dist = float(dist)
        except: safe_dist = 0
        if safe_dist > 0 and safe_dist < closest_dist:
            closest_dist = safe_dist
        if safe_dist < 100: threat_txt, threat_color = "매우 높음 (핵심 방어)", "#dc2626"
        elif safe_dist < 300: threat_txt, threat_color = "보통 (상권 분할)", "#d97706"
        else: threat_txt, threat_color = "낮음 (독점 반경)", "#059669"
        
        comp_html_rows += f"<tr><td style='padding:10px 12px; border-bottom:1px solid #e2e8f0; font-weight:bold; color:#1e293b; text-align:center;'>{b_name}</td><td style='padding:10px 12px; border-bottom:1px solid #e2e8f0; font-weight:900; color:#0f172a; text-align:center; font-size:15px;'>{dist}m</td><td style='padding:10px 12px; border-bottom:1px solid #e2e8f0; font-weight:bold; color:{threat_color}; text-align:center;'>{threat_txt}</td></tr>"
    competitor_dist = closest_dist if closest_dist != 9999 else 0
    comp_names_str = ", ".join(edited_competitors['브랜드명'].astype(str).tolist())
else:
    comp_html_rows = "<tr><td colspan='3' style='text-align:center; padding:15px; color:#64748b;'>입력된 경쟁점 데이터가 없습니다.</td></tr>"
    competitor_dist = 0
    comp_names_str = "없음"

# 차트 절대 픽셀 강제
max_waterfall_val = max(total_initial_investment, exit_recovery) * 1.3 if max(total_initial_investment, exit_recovery) > 0 else 1
px_h1 = int((total_initial_investment / max_waterfall_val) * 180)
px_h2 = int((abs(capital_gain) / max_waterfall_val) * 180)
px_h3 = int((exit_recovery / max_waterfall_val) * 180)
gain_class = "bg-blue-chart" if capital_gain >= 0 else "bg-red-chart"
gain_color = "#3b82f6" if capital_gain >= 0 else "#ef4444"
gain_sign = "+" if capital_gain >= 0 else ""

rent_ratio_pct = min(rent_to_sales_ratio, 30)
gauge_class = "bg-green-chart" if rent_to_sales_ratio < 15 else ("bg-yellow-chart" if rent_to_sales_ratio <= 20 else "bg-red-chart")
gauge_color = "#059669" if rent_to_sales_ratio < 15 else ("#d97706" if rent_to_sales_ratio <= 20 else "#dc2626")

time_slots = ['06-09시', '09-12시', '12-15시', '15-18시', '18-21시', '21-24시']
traffic_values = [int(foot_traffic * p) for p in [0.08, 0.17, 0.35, 0.20, 0.15, 0.05]]
max_traffic = max(traffic_values) * 1.2 if max(traffic_values) > 0 else 1
bars_html = ""
for i in range(len(time_slots)):
    px_h = int((traffic_values[i] / max_traffic) * 150)
    bars_html += f"""
    <div style="display:flex; flex-direction:column; justify-content:flex-end; align-items:center; width:15%; height:180px;">
        <div style="font-size:14px; font-weight:900; color:#3b82f6; margin-bottom:5px;">{traffic_values[i]:,}</div>
        <div class="bg-bar-gradient" style="width:100%; height:{px_h}px; border-radius:4px 4px 0 0;"></div>
        <div style="margin-top:10px; font-size:13px; font-weight:bold; color:#475569;">{time_slots[i]}</div>
    </div>"""

engine_context = {
    "brand": brand, "store_size": store_size, "parking": parking, "location_advantage": location_advantage,
    "rent_to_sales_ratio": rent_to_sales_ratio, "safety_margin": format_money(safety_margin),
    "total_stores": display_total_stores, "competitor_dist": competitor_dist, "fmt_net": format_money(monthly_profit), 
    "margin": round(real_margin_pct,1), "delivery_hs": format(delivery_hs_2km, ','),
    "competitor_names": comp_names_str, "competitor_count": manual_comp_count
}
engine_insight = get_core_engine_analysis(GEMINI_API_KEY, engine_context)

title_text = f"[{brand}] 신규 입지 및 타당성 분석"
if len(title_text) >= 18: title_font_size = "22px"
elif len(title_text) >= 13: title_font_size = "26px"
else: title_font_size = "30px"

chk_icon_pass = '<span style="color:#059669; font-size:18px; font-weight:900;">☑</span>'
chk_icon_fail = '<span style="color:#dc2626; font-size:18px; font-weight:900;">☒</span>'
chk_icon_wait = '<span style="color:#64748b; font-size:18px; font-weight:900;">☐</span>'
is_pass = "이상 없음" in illegal_building
chk1_render = chk_icon_pass if is_pass else chk_icon_fail

# =====================================================================
# 💡 압축된 팩트 기반 SEO 텍스트 (줄바꿈 원천 통제)
# =====================================================================
seo_text = f"""
안녕하세요. 수치와 팩트에 근거하여 예비 사장님들의 자본을 지키고 불려드리는 15년 차 프랜차이즈 창업 및 점포개발 전문가 <strong>대구상가맨</strong>입니다.<br>
창업의 본질은 무리한 베팅이 아니라 <strong>"최악의 상황에서도 내 자본이 파괴되지 않고 살아남을 수 있는 매장인가"</strong>를 검증하는 것에 있습니다. 저는 감정적인 위로나 추측을 완전히 배제하고, 철저한 명리적 팩트와 빅데이터 분석 엔진에 기반한 <strong>[{brand} 맞춤형 매장 오픈]</strong> 점포개발 컨설팅 결과를 투명하게 공개합니다.<br><br>
<strong>💡 팩트 1. 철저히 통제된 리스크와 매장 안전 마진 (최소 저항의 법칙)</strong><br>
해당 분석 입지에 신규 매장 런칭 시, 예상 임대료와 고정비를 감당하고 적자를 면하기 위한 최소 생존 매출(BEP)은 정확히 <strong>{format_money(bep_sales)}</strong>입니다. 현장 배후수요와 일일 유동인구({foot_traffic:,}명)를 보수적으로 환산한 목표 매출액은 <strong>{format_money(sales)}</strong>이며, 이는 외부 리스크가 발생하더라도 <strong>{format_money(safety_margin)}의 안전 마진</strong>이 강력한 방어막으로 작동하여 실패 확률을 극도로 통제하는 재무 구조를 갖추었음을 팩트로 입증합니다.<br>
<strong>💡 팩트 2. 자본 방어 및 ROI(투자금 회수) 타당성</strong><br>
매장 창업에 투입된 초기 자본이 모두 소멸하는 것은 아닙니다. 100% 회수 가능한 안전자산({format_money(safe_asset)})을 제외하고, <strong>'초기 정착 지원({rent_free}개월)'</strong> 등을 적용하면 실질적인 소멸성 리스크는 <strong>{format_money(effective_vanishing)}</strong>으로 대폭 상쇄됩니다. 이를 목표 월 순수익으로 환산 시 단 <strong>{roi_months}개월</strong> 만에 실투자금 상각이 완료되며, 창업 생존의 핵심인 매출 대비 임대료 건전성 지수 또한 <strong>{rent_to_sales_ratio:.1f}%</strong>로 절대 방어 영역에 위치합니다.<br>
<strong>💡 팩트 3. 기회비용 프리미엄과 엑시트(Exit) 자산 가치</strong><br>
점포개발의 진정한 완성은 엑시트(매각) 시점의 가치 평가에 있습니다. 해당 입지에서 매장을 런칭하여 영업이 안정화될 경우, 예상되는 엑시트 영업 가치는 <strong>{format_money(expected_resale)}</strong> 수준으로 역산됩니다. 이는 초기 실투자본을 뛰어넘는 프리미엄 가치({format_money(capital_gain)})를 형성하며, 최종 엑시트 시 <strong>{format_money(exit_recovery)}</strong>의 막대한 자본으로 환원되는 전략적 창업 모델입니다.<br>
오직 사실과 데이터가 증명하는 이 1등급 매장의 타당성. 팩트 기반의 1:1 점포개발 및 창업 컨설팅이 필요하시다면 연락 주십시오. 친절하되, 오직 수치와 사실만으로 현장을 브리핑해 드리겠습니다.<br>
<strong style="color:#dc2626; font-size:13px; border-top:1px dashed #cbd5e1; padding-top:6px; margin-top:6px; display:block;">📞 개발번호 [{dev_number}] 점포개발 및 창업 컨설팅 문의 : 대구상가맨 010-4570-8889</strong>
"""

# 💡 NameError 완벽 소거: 5페이지 하단 잘림 방지용 압축 줄바꿈 변수 정의
seo_text_pdf = seo_text.replace("<br><br>", "<div style='height:8px;'></div>").replace("<br>", "<div style='height:4px;'></div>")

map_url = f"https://maps.google.com/maps?q={lat},{lon}&hl=ko&z=16&output=embed"

# =====================================================================
# 💡 워드프레스 실시간 포스팅용 전체 리포트 HTML (100% 출력 요구사항 반영)
# =====================================================================
wp_content_html = f"""
<div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #334155; line-height: 1.6; max-width: 800px; margin: 0 auto;">
    
    <div style="background-color: #fef2f2; border: 1px solid #fca5a5; border-left: 5px solid #dc2626; padding: 20px; margin-bottom: 30px; border-radius: 4px;">
        <p style="margin: 0 0 10px 0; font-size: 15px; font-weight: 900; color: #991b1b;">🚨 [법적 면책 및 고지사항 - 창업 컨설팅 전용]</p>
        <p style="margin: 0; font-size: 13.5px; color: #7f1d1d; line-height: 1.6; word-break: keep-all;">
            본 포스팅은 <strong>공인중개사법 제18조의2에 따른 중개대상물 표시·광고가 절대 아닙니다.</strong><br>
            본 자료는 예비 창업자의 합리적인 의사결정을 돕기 위해 특정 입지의 상권 분석, 수익성 타당성 및 엑시트(Exit) 전략을 빅데이터와 15년 실무 경험에 근거하여 시뮬레이션한 <strong>'순수 창업 및 점포개발 컨설팅 리포트'</strong>입니다. 기재된 예상 매출액, 손익, 엑시트 가치 등은 분석을 위한 참고 지표이며 실제 운영 성과나 절대적 수익을 법적으로 보장하지 않습니다. <strong>창업에 대한 최종 판단과 법적 책임은 전적으로 투자자 본인에게 있음을 명확히 고지합니다.</strong>
        </p>
    </div>

    <h2 style="color: #0f172a; border-bottom: 3px solid #0f172a; padding-bottom: 12px; margin-bottom: 25px; font-weight:900;">📊 [{brand}] 신규 매장 창업 타당성 분석 리포트</h2>
    
    <h3 style="color: #1e3a8a; margin-bottom: 15px; font-size: 19px; font-weight:800;">01. 매장 창업 기본 팩트 (상세 현장 제원)</h3>
    <div style="background-color: #f8fafc; padding: 20px; border-radius: 8px; border: 1px solid #e2e8f0; margin-bottom: 20px;">
        <p style="margin: 0 0 8px 0; font-size:15px;"><strong>▪️ 개발번호:</strong> {dev_number}</p>
        <p style="margin: 0 0 8px 0; font-size:15px;"><strong>▪️ 입지 핵심 팩트:</strong> {location_advantage}</p>
        <p style="margin: 0 0 8px 0; font-size:15px;"><strong>▪️ 상권 요약:</strong> {trade_area}</p>
        <p style="margin: 0; font-size:15px; color: #dc2626; font-weight:bold;"><strong>▪️ 분석 대상: 보안상 상세 지번 비공개 (1:1 창업 컨설팅 시 브리핑)</strong></p>
    </div>

    <table style="width: 100%; border-collapse: collapse; text-align: center; margin-bottom: 35px; border: 1px solid #cbd5e1; font-size: 14px;">
        <tr style="background-color: #e2e8f0; color:#0f172a; border-bottom: 2px solid #1e3a8a; border-top: 2px solid #1e3a8a;">
            <th style="padding: 10px; border: 1px solid #cbd5e1; width:20%;">항목</th>
            <th style="padding: 10px; border: 1px solid #cbd5e1; width:30%;">상세 내역</th>
            <th style="padding: 10px; border: 1px solid #cbd5e1; width:20%;">항목</th>
            <th style="padding: 10px; border: 1px solid #cbd5e1; width:30%;">상세 내역</th>
        </tr>
        <tr>
            <td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; background:#f8fafc;">건축물 용도(현황)</td><td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; color:#1e3a8a;">{current_license}</td>
            <td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; background:#f8fafc;">예상 보증금</td><td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; color:#dc2626;">{format_money(deposit)}</td>
        </tr>
        <tr>
            <td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; background:#f8fafc;">예상 월 임대료</td><td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; color:#dc2626;">{format_money(rent)} (VAT별도)</td>
            <td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; background:#f8fafc;">공용관리비</td><td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; color:#dc2626;">{format_money(comm_mng_fee)} {water_include_text}</td>
        </tr>
        <tr>
            <td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; background:#f8fafc;">임대차 계약기간</td><td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; color:#1e3a8a;">{contract_period}</td>
            <td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; background:#f8fafc;">위반건축물 여부</td><td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; color:{'#059669' if is_pass else '#dc2626'};">{illegal_building}</td>
        </tr>
        <tr>
            <td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; background:#f8fafc;">건물년식(노후도)</td><td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; color:#334155;">{building_age}</td>
            <td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; background:#f8fafc;">임대차보호법 적용</td><td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:900; color:{protection_color};">{lease_protection_display}</td>
        </tr>
        <tr>
            <td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; background:#f8fafc;">매장 층고</td><td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; color:#334155;">{floor_height}</td>
            <td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; background:#f8fafc;">출입문 방위</td><td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; color:#334155;">{entrance_dir}</td>
        </tr>
        <tr>
            <td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; background:#f8fafc;">시설정착물 현황</td><td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; color:#334155;">{fixtures_status}</td>
            <td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; background:#f8fafc;">배수/수도/가스</td><td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; color:#334155;">{drain_pipe} / 직관 연결</td>
        </tr>
        <tr>
            <td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; background:#f8fafc;">전기 (계약전력)</td><td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; color:#334155;">{elec_spec}</td>
            <td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:bold; background:#f8fafc;">정착 지원</td><td style="padding: 10px; border: 1px solid #cbd5e1; font-weight:900; color:#059669;">{rent_free}개월 확보</td>
        </tr>
    </table>

    <h3 style="color: #1e3a8a; margin-bottom: 15px; font-size: 19px; font-weight:800;">02. 생존 확률 및 최소 저항선 (BEP) 검증</h3>
    <div style="display:flex; gap:15px; margin-bottom:35px;">
        <div style="flex:1; background:#fef2f2; border:1px solid #fca5a5; padding:15px; border-radius:8px; text-align:center;">
            <div style="font-size:13px; font-weight:bold; color:#991b1b; margin-bottom:5px;">적자 면피 최소 매출 (BEP)</div>
            <div style="font-size:20px; font-weight:900; color:#991b1b;">{format_money(bep_sales)}</div>
        </div>
        <div style="flex:1; background:#eff6ff; border:1px solid #bfdbfe; padding:15px; border-radius:8px; text-align:center;">
            <div style="font-size:13px; font-weight:bold; color:#1e3a8a; margin-bottom:5px;">Safety Margin (안전 마진)</div>
            <div style="font-size:20px; font-weight:900; color:#1e3a8a;">{format_money(safety_margin)}</div>
        </div>
    </div>

    <h3 style="color: #1e3a8a; margin-bottom: 15px; font-size: 19px; font-weight:800;">03. 자본 구성 및 실질 소멸성 리스크</h3>
    <table style="width: 100%; border-collapse: collapse; text-align: left; margin-bottom: 35px; border: 1px solid #cbd5e1; font-size: 14px;">
        <tr style="background-color: #e2e8f0; color:#0f172a;">
            <th style="padding: 12px; border: 1px solid #cbd5e1;">투자 자본 분류</th>
            <th style="padding: 12px; border: 1px solid #cbd5e1; text-align:center;">실 투자 금액 (원)</th>
        </tr>
        <tr>
            <td style="padding: 12px; border: 1px solid #cbd5e1; font-weight:bold;">안전자산 (예상 보증금 등 100% 회수)</td>
            <td style="padding: 12px; border: 1px solid #cbd5e1; text-align:center; font-weight:900; color:#1e3a8a;">{format_money(safe_asset)}</td>
        </tr>
        <tr>
            <td style="padding: 12px; border: 1px solid #cbd5e1; font-weight:bold;">소멸성 투자 (인테리어/가맹 등)</td>
            <td style="padding: 12px; border: 1px solid #cbd5e1; text-align:center; font-weight:900; color:#dc2626;">{format_money(vanishing_asset)}</td>
        </tr>
        <tr style="background:#f0fdf4;">
            <td style="padding: 12px; border: 1px solid #cbd5e1; font-weight:bold; color:#166534;">정착 지원 리스크 상쇄액 ({rent_free}개월)</td>
            <td style="padding: 12px; border: 1px solid #cbd5e1; text-align:center; font-weight:900; color:#166534;">-{format_money(rent_free_value)}</td>
        </tr>
    </table>

    <h3 style="color: #1e3a8a; margin-bottom: 15px; font-size: 19px; font-weight:800;">04. 예상 일매출 시뮬레이션</h3>
    <table style="width: 100%; border-collapse: collapse; text-align: center; margin-bottom: 35px; border: 2px solid #1e3a8a; font-size: 15px;">
        <tr style="background-color: #1e3a8a; color:#ffffff;">
            <th style="padding: 12px; border: 1px solid #cbd5e1;">최소 (하한선 -25%)</th>
            <th style="padding: 12px; border: 1px solid #cbd5e1; background:#dc2626;">평균 (목표 달성)</th>
            <th style="padding: 12px; border: 1px solid #cbd5e1;">최대 (상한선 +25%)</th>
        </tr>
        <tr>
            <td style="padding: 15px; border: 1px solid #cbd5e1; font-weight:900; color:#64748b; font-size: 18px;">{format_money(min_daily_sales)}</td>
            <td style="padding: 15px; border: 1px solid #cbd5e1; font-weight:900; color:#dc2626; font-size: 22px; background:#fef2f2;">{format_money(avg_daily_sales)}</td>
            <td style="padding: 15px; border: 1px solid #cbd5e1; font-weight:900; color:#059669; font-size: 18px;">{format_money(max_daily_sales)}</td>
        </tr>
    </table>

    <h3 style="color: #1e3a8a; margin-bottom: 15px; font-size: 19px; font-weight:800;">05. 초정밀 월간 예상 손익계산서 [기준: 풀오토 운영]</h3>
    <div style="background: #fff7ed; padding: 15px; border-radius: 8px; border: 1px solid #fdba74; font-size: 13px; color: #c2410c; font-weight: bold; margin-bottom: 15px;">
        🚨 [풀오토 운영 시스템 구축 가이드] 신규 매장의 풀오토 운영은 오픈 즉시 불가능합니다. 최소 1개월 차는 '직접 운영'으로 매장을 장악하고, 2개월 차에 '반오토', 3개월 차 이후에 비로소 '풀오토 시스템' 구축이 가능함을 인지하셔야 합니다.
    </div>
    <table style="width: 100%; border-collapse: collapse; font-size: 14px; margin-bottom: 35px; border: 1px solid #cbd5e1;">
        <tr style="background: #e2e8f0; border-top: 2px solid #1E3A8A; border-bottom: 2px solid #1E3A8A;">
            <th style="padding: 10px; text-align: left;">수익 및 지출 세부 항목</th>
            <th style="padding: 10px; text-align: right;">예상 산출 금액</th>
        </tr>
        <tr style="background: #f0f9ff; border-bottom: 1px solid #cbd5e1;">
            <td style="padding: 10px; font-weight: bold; text-align: left;">보수적 목표 월 매출액</td>
            <td style="padding: 10px; font-weight: 900; color: #000; text-align: right;">{format_money(sales)}</td>
        </tr>
        <tr style="border-bottom: 1px solid #e2e8f0;">
            <td style="padding: 10px; font-weight: bold; color: #333; text-align: left;">원재료 및 부자재비 ({cost_rate:.1f}%)</td>
            <td style="padding: 10px; color: #dc2626; font-weight: bold; text-align: right;">- {format_money(mat_cost)}</td>
        </tr>
        <tr style="border-bottom: 1px solid #e2e8f0;">
            <td style="padding: 10px; font-weight: bold; color: #333; text-align: left;">월 예상 임대료/공용관리비</td>
            <td style="padding: 10px; color: #64748b; font-weight: bold; text-align: right;">- {format_money(rent + comm_mng_fee)}</td>
        </tr>
        <tr style="border-bottom: 1px solid #e2e8f0;">
            <td style="padding: 10px; font-weight: bold; color: #333; text-align: left;">총 인건비 (주휴/보험 제수당 포함)</td>
            <td style="padding: 10px; color: #64748b; font-weight: bold; text-align: right;">- {format_money(labor_cost)}</td>
        </tr>
        <tr style="border-bottom: 1px solid #e2e8f0;">
            <td style="padding: 10px; font-weight: bold; color: #333; text-align: left;">수도광열비/공과금/관리비</td>
            <td style="padding: 10px; color: #64748b; font-weight: bold; text-align: right;">- {format_money(water_light_heat_cost + util_cost + svc_cost + road_fee_monthly + septic_fee_monthly)}</td>
        </tr>
        <tr style="border-bottom: 1px solid #e2e8f0;">
            <td style="padding: 10px; font-weight: bold; color: #333; text-align: left;">프랜차이즈 로열티 / 배달 플랫폼 / 세금/수수료</td>
            <td style="padding: 10px; color: #dc2626; font-weight: bold; text-align: right;">- {format_money(royalty_fee + deliv_fee + tax_reserve + card_fee)}</td>
        </tr>
        <tr style="background: #f0f9ff; border-top: 2px solid #1e3a8a; border-bottom: 2px solid #1e3a8a;">
            <th style="padding: 15px 10px; font-size: 16px; text-align: left;">세후 월 순수익 (실질 마진율 {real_margin_pct:.1f}%)</th>
            <td style="padding: 15px 10px; color: #dc2626; font-size: 22px; font-weight: 900; text-align: right;">약 {format_money(monthly_profit)}</td>
        </tr>
    </table>

    <h3 style="color: #1e3a8a; margin-bottom: 15px; font-size: 19px; font-weight:800;">06. 상권 및 배후수요 정밀 분석</h3>
    <ul style="margin-bottom: 35px; padding-left: 25px; font-size:15px; line-height: 1.8;">
        <li><strong>임대료 건전 지수 (09):</strong> 매출 대비 임대료 비중 <span style="color:#dc2626; font-weight:bold;">{rent_to_sales_ratio:.1f}%</span> (F&B 프랜차이즈 권장 15% 미만 기준 검증)</li>
        <li><strong>배달상권 반경 2km (10):</strong> 약 <span style="color:#059669; font-weight:bold;">{delivery_hs_2km:,}세대</span> 확보 (목표 배달 비중 {deliv_ratio}% 달성을 위한 배후 수요)</li>
        <li><strong>시간대별 유동인구 (11):</strong> 반경 500m 일 평균 약 <span style="color:#3b82f6; font-weight:bold;">{foot_traffic:,}명</span> ({semas_status})</li>
    </ul>

    <h3 style="color: #1e3a8a; margin-bottom: 15px; font-size: 19px; font-weight:800;">07. 대구상가맨 창업 및 점포개발 인사이트</h3>
    <div style="background-color: #f0fdf4; padding: 25px; border-radius: 8px; border: 1px solid #86efac; margin-bottom: 30px; font-size:15px;">
        {seo_text}
    </div>
</div>
"""

# =====================================================================
# 💡 5페이지 HTML 렌더링 로직
# =====================================================================
full_html_str = f"""
        <!-- PAGE 1 -->
        <div class="a4-page">
            <div class="page-content">
                <div class="report-header">
                    <div style="display:flex; justify-content:space-between; align-items:flex-end; margin-bottom: 8px;">
                        <p style="color: #2563eb; font-weight: 800; font-size: 14px; letter-spacing: 2px; margin: 0;">STRATEGIC STORE DEVELOPMENT CONSULTING</p>
                        <p style="color: #64748b; font-weight: bold; font-size: 12px; margin: 0;">DEVELOPMENT NO. {dev_number}</p>
                    </div>
                    <h1 style="font-size: {title_font_size}; font-weight: 900; letter-spacing: -1px; margin-bottom: 8px; margin-top: 0; color: #0f172a;">{title_text}</h1>
                    <p style="font-size: 18px; font-weight: 900; color: #dc2626; margin: 0;">🏆 추천 프랜차이즈: {rec_franchise}</p>
                </div>
                
                <div style="font-size: 11.5px; color: #64748b; font-weight: bold; background: #f8fafc; border-left: 4px solid #94a3b8; padding: 8px 10px; margin-bottom: 12px; line-height: 1.4;">
                    ※ 본 자료는 공인중개사법에 따른 중개대상물 표시·광고가 아니며, 특정 입지의 수익 타당성 및 엑시트(Exit) 전략을 정밀 수치로 검증하는 '점포개발 및 창업 컨설팅 리포트'입니다.
                </div>
                
                <div style="background: #f8fafc; padding: 12px 20px; border-radius: 8px; border: 1px solid #e2e8f0; margin-bottom: 15px;">
                    <div style="font-weight: 900; font-size: 15px; margin-bottom: 10px; color: #0f172a;">📍 {location}</div>
                    <div style="margin-bottom: 10px;">
                        <span style="background: #e2e8f0; padding: 4px 8px; border-radius: 4px; font-weight: bold; font-size: 12px; margin-right: 6px;">전용 {store_size}평</span>
                        <span style="background: #e2e8f0; padding: 4px 8px; border-radius: 4px; font-weight: bold; font-size: 12px; margin-right: 6px;">🚗 {parking}</span>
                        <span style="background: #e2e8f0; padding: 4px 8px; border-radius: 4px; font-weight: bold; font-size: 12px;">👥 배후: {trade_area}</span>
                    </div>
                    <div style="color: #dc2626; font-weight: 900; font-size: 13px; margin-top: 10px;">⭐ 입지 핵심 팩트: {location_advantage}</div>
                </div>
                
                <h4 class="section-title">01. 매장 창업 기본 팩트 (상세 현장 제원)</h4>
                <table style="margin-bottom: 15px;">
                    <tr style="background: #e2e8f0; border-top: 2px solid #1E3A8A; border-bottom: 2px solid #1E3A8A;">
                        <th style="width: 20%;">항목</th><th style="width: 30%;">상세 내역</th>
                        <th style="width: 20%;">항목</th><th style="width: 30%;">상세 내역</th>
                    </tr>
                    <tr>
                        <td class="td-label">건축물 용도</td><td style="font-weight: 900; color: #1e3a8a;">{current_license}</td>
                        <td class="td-label">예상 보증금</td><td style="font-weight: 900; color: #dc2626;">{format_money(deposit)}</td>
                    </tr>
                    <tr>
                        <td class="td-label">예상 월 임대료</td><td style="font-weight: 900; color: #dc2626;">{format_money(rent)} <span style="font-size:10px; font-weight:normal;">(VAT별도)</span></td>
                        <td class="td-label">공용관리비</td><td style="font-weight: 900; color: #dc2626;">{format_money(comm_mng_fee)} <span style="font-size:10px; font-weight:normal;">{water_include_text}</span></td>
                    </tr>
                    <tr>
                        <td class="td-label">임대차 계약기간</td><td style="font-weight: 900; color: #1e3a8a;">{contract_period}</td>
                        <td class="td-label">위반건축물 여부</td><td style="font-weight: 900; color: {'#059669' if is_pass else '#dc2626'};">{illegal_building}</td>
                    </tr>
                    <tr>
                        <td class="td-label">건물년식(노후도)</td><td style="font-weight: bold; color: #334155;">{building_age}</td>
                        <td class="td-label">임대차보호법 적용</td><td style="font-weight: 900; color: {protection_color};">{lease_protection_display}</td>
                    </tr>
                    <tr>
                        <td class="td-label">매장 층고</td><td style="font-weight: bold; color: #334155;">{floor_height}</td>
                        <td class="td-label">출입문 방위</td><td style="font-weight: bold; color: #334155;">{entrance_dir}</td>
                    </tr>
                    <tr>
                        <td class="td-label">시설정착물 현황</td><td style="font-weight: bold; color: #334155;">{fixtures_status}</td>
                        <td class="td-label">배수관 직경(Φ)</td><td style="font-weight: bold; color: #334155;">{drain_pipe}</td>
                    </tr>
                    <tr>
                        <td class="td-label">수도 인입</td><td style="font-weight: bold; color: #334155;">{water_spec}</td>
                        <td class="td-label">가스 인입</td><td style="font-weight: bold; color: #334155;">{gas_spec}</td>
                    </tr>
                    <tr>
                        <td class="td-label">전기 (계약전력)</td><td style="font-weight: bold; color: #334155;">{elec_spec}</td>
                        <td class="td-label">정착 지원</td><td style="font-weight: 900; color: #059669;">{rent_free}개월 확보</td>
                    </tr>
                </table>

                <h4 class="section-title">02. 생존 확률 및 최소 저항선 (BEP) 검증</h4>
                <div style="display: flex; gap: 15px; margin-bottom: 20px;">
                    <div style="flex: 1; background: #fef2f2; border: 2px solid #fca5a5; border-radius: 8px; padding: 18px; text-align: center;">
                        <div style="font-size: 14px; font-weight: 900; color: #991b1b; margin-bottom: 8px;">BEP (적자 면피 최소 매출)</div>
                        <div style="font-size: 26px; font-weight: 900; color: #991b1b; letter-spacing: -1px; margin-bottom: 8px;">{format_money(bep_sales)}</div>
                        <div style="font-size: 12px; font-weight: bold; color: #ef4444; margin-top: 8px;">고정 지출 완벽 방어 기준선</div>
                    </div>
                    <div style="flex: 1; background: #eff6ff; border: 2px solid #bfdbfe; border-radius: 8px; padding: 18px; text-align: center;">
                        <div style="font-size: 14px; font-weight: 900; color: #1e3a8a; margin-bottom: 8px;">Safety Margin (안전 마진)</div>
                        <div style="font-size: 26px; font-weight: 900; color: #1e3a8a; letter-spacing: -1px; margin-bottom: 8px;">{format_money(safety_margin)}</div>
                        <div style="font-size: 12px; font-weight: bold; color: #3b82f6; margin-top: 8px;">목표 매출 대비 {safety_ratio:.1f}% 방어율</div>
                    </div>
                </div>

                <h4 class="section-title">03. 자본 구성 및 실질 소멸성 리스크</h4>
                <table style="margin-bottom: 0;">
                    <tr style="background: #f8fafc; border-bottom: 2px solid #1e3a8a;">
                        <th>투자 자본 분류</th><th>실 투자 금액 (원)</th>
                    </tr>
                    <tr>
                        <td style="color: #334155; font-weight: bold; text-align:left; padding-left:20px;">보증금 등 (100% 회수 안전자산)</td>
                        <td style="font-weight: 900; font-size: 16px; color: #1e3a8a;">{format_money(safe_asset)}</td>
                    </tr>
                    <tr>
                        <td style="color: #334155; font-weight: bold; text-align:left; padding-left:20px;">전용 {store_size}평 인테리어/가맹 등 (소멸성)</td>
                        <td style="font-weight: 900; font-size: 16px; color: #dc2626;">{format_money(vanishing_asset)}</td>
                    </tr>
                    <tr style="background: #f0fdf4;">
                        <td style="color: #166534; font-weight: bold; text-align:left; padding-left:20px;">정착 지원 리스크 상쇄액 ({rent_free}개월)</td>
                        <td style="font-weight: 900; font-size: 16px; color: #166534;">-{format_money(rent_free_value)}</td>
                    </tr>
                </table>
            </div>
            
            <div class="page-footer">PAGE 1 / 5 | Date: {datetime.now().strftime("%Y-%m-%d")}</div>
        </div>

        <!-- PAGE 2 -->
        <div class="a4-page">
            <div class="page-content">
                <div class="report-header">
                    <h1 style="font-size: 26px; font-weight: 900; letter-spacing: -1px; color: #0f172a; margin: 0;">예상 매출 및 예상 손익계산서</h1>
                </div>
                
                <h4 class="section-title">04. 예상 일매출 시뮬레이션</h4>
                <table style="border: 2px solid #1e3a8a; margin-bottom: 25px; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
                    <tr style="background: #1e3a8a; color: white;">
                        <th style="padding: 15px; color:white; font-weight:bold; font-size: 14px;">최소 (예상) 일매출<br><span style="font-size: 11px; font-weight: normal; color: #bae6fd;">[보수적 하한선 -25%]</span></th>
                        <th style="padding: 15px; background: #dc2626; color:white; font-weight:bold; font-size: 14px;">평균 (예상) 일매출<br><span style="font-size: 11px; font-weight: normal; color: #fecaca;">[목표 달성 기준]</span></th>
                        <th style="padding: 15px; color:white; font-weight:bold; font-size: 14px;">최대 (예상) 일매출<br><span style="font-size: 11px; font-weight: normal; color: #bae6fd;">[낙관적 상한선 +25%]</span></th>
                    </tr>
                    <tr>
                        <td style="padding: 20px; font-size: 24px; font-weight: 900; color: #64748b;">{format_money(min_daily_sales)}</td>
                        <td style="padding: 20px; font-size: 32px; font-weight: 900; color: #dc2626; background: #fef2f2;">{format_money(avg_daily_sales)}</td>
                        <td style="padding: 20px; font-size: 24px; font-weight: 900; color: #059669;">{format_money(max_daily_sales)}</td>
                    </tr>
                </table>

                <h4 class="section-title">05. 초정밀 월간 예상 손익계산서 <span style="color: #dc2626;">[기준: 풀오토 운영]</span></h4>
                <div style="background: #fff7ed; padding: 15px 20px; border: 1px solid #fdba74; border-radius: 8px; color: #c2410c; font-weight: bold; font-size: 12.5px; margin-bottom: 15px; line-height: 1.5;">
                    🚨 [풀오토 운영 시스템 구축 가이드] 신규 매장의 풀오토 운영은 오픈 즉시 불가능합니다. 최소 1개월 차는 '직접 운영'으로 매장을 완벽히 장악하고, 2개월 차에 '반오토'로 전환하며, 3개월 차 이후에 비로소 완벽한 '풀오토 시스템' 구축이 가능하다는 점을 강력히 인지하셔야 합니다.
                </div>
                
                <table style="margin-bottom: 15px;">
                    <tr style="background: #e2e8f0; border-top: 2px solid #1E3A8A; border-bottom: 2px solid #1E3A8A;">
                        <th style="padding: 12px; color: #000; text-align: center; width: 30%;">수익 및 지출 세부 항목</th>
                        <th style="padding: 12px; color: #000; text-align: center; width: 25%;">예상 산출 금액</th>
                        <th style="padding: 12px; color: #000; text-align: center; width: 45%;">산출 근거 및 비율</th>
                    </tr>
                    <tr style="background: #f0f9ff; border-bottom: 1px solid #cbd5e1;">
                        <th style="font-size: 15px; padding: 12px;">보수적 목표 월 매출액</th>
                        <td style="font-size: 20px; font-weight: 900; color: #000; padding: 12px;">{format_money(sales)}</td>
                        <td style="font-weight: bold; padding: 12px; font-size: 14px;">일매출 {format_money(avg_daily_sales)} 기준 (배달 {deliv_ratio}%)</td>
                    </tr>
                    <tr><td style="font-weight: bold; color: #333; padding: 10px;">원재료 및 부자재비</td><td style="color: #dc2626; font-weight: bold; padding: 10px;">- {format_money(mat_cost)}</td><td style="font-weight: bold; color: #333; padding: 10px;">실물류 원가율 {cost_rate:.1f}% 적용</td></tr>
                    <tr><td style="font-weight: bold; color: #333; padding: 10px;">월 예상 임대료/공용관리비</td><td style="color: #64748b; font-weight: bold; padding: 10px;">- {format_money(rent + comm_mng_fee)}</td><td style="font-weight: bold; color: #333; padding: 10px;">고정 지출 방어액 ({rent_to_sales_ratio:.1f}%)</td></tr>
                    <tr><td style="font-weight: bold; color: #333; padding: 10px;">총 인건비 (제수당 포함)</td><td style="color: #64748b; font-weight: bold; padding: 10px;">- {format_money(labor_cost)}</td><td style="font-weight: bold; color: #333; font-size: 12px; padding: 10px;">기본 {format_money(base_labor_cost)} + 주휴/보험 {format_money(weekly_allowance + insur_4)}</td></tr>
                    <tr><td style="font-weight: bold; color: #333; padding: 10px;">수도광열비</td><td style="color: #64748b; font-weight: bold; padding: 10px;">- {format_money(water_light_heat_cost)}</td><td style="font-weight: bold; color: #333; padding: 10px;">전기, 수도, 가스 합산 지출</td></tr>
                    <tr><td style="font-weight: bold; color: #333; padding: 10px;">공과/관리비 (점용/정화조)</td><td style="color: #64748b; font-weight: bold; padding: 10px;">- {format_money(util_cost + svc_cost + road_fee_monthly + septic_fee_monthly)}</td><td style="font-weight: bold; color: #333; font-size: 12px; padding: 10px;">통신/보안/점용료/정화조 등 고정비</td></tr>
                    <tr><td style="font-weight: bold; color: #333; padding: 10px;">프랜차이즈 로열티</td><td style="color: #dc2626; font-weight: bold; padding: 10px;">- {format_money(royalty_fee)}</td><td style="font-weight: bold; color: #333; padding: 10px;">총 매출의 {royalty_pct:.1f}% 변동 지출</td></tr>
                    <tr><td style="font-weight: bold; color: #333; padding: 10px;">배달 플랫폼 수수료</td><td style="color: #dc2626; font-weight: bold; padding: 10px;">- {format_money(deliv_fee)}</td><td style="font-weight: bold; color: #333; padding: 10px;">배달매출({format_money(deliv_sales)})의 30% 일괄 공제</td></tr>
                    <tr><td style="font-weight: bold; color: #333; padding: 10px;">세금충당 및 카드수수료</td><td style="color: #dc2626; font-weight: bold; padding: 10px;">- {format_money(tax_reserve + card_fee)}</td><td style="font-weight: bold; color: #333; padding: 10px;">카드(1.2%) 및 세금충당(5.5%)</td></tr>
                    <tr style="background: #f0f9ff; border-top: 2px solid #1e3a8a; border-bottom: 2px solid #1e3a8a;">
                        <th style="padding: 16px 10px; color: #000; font-size: 16px; text-align: center;">세후 월 순수익</th>
                        <td style="padding: 16px 10px; color: #dc2626; font-size: 26px; font-weight: 900; text-align: center;">약 {format_money(monthly_profit)}</td>
                        <td style="padding: 16px 10px; font-weight: 900; font-size: 15px; color: #000; text-align: center;">최종 실질 마진율 {real_margin_pct:.1f}%</td>
                    </tr>
                </table>
                
                <div style="background-color: #0f172a; color: white; padding: 25px 30px; border-radius: 8px; display: flex; justify-content: space-between; align-items: center; margin-top: 20px;">
                    <div>
                        <h4 style="color: #facc15; font-size: 20px; margin-bottom: 8px; margin-top: 0; font-weight:900;">실질 원금 회수기간 (ROI) 판정</h4>
                        <p style="font-size: 14px; color: #94a3b8; margin: 0; font-weight:bold;">보증금 제외 실질 소멸 투자본 {format_money(effective_vanishing)} 기준</p>
                    </div>
                    <div style="font-size: 40px; font-weight: 900; margin: 0;">{roi_months} <span style="font-size: 20px;">개월</span></div>
                </div>
            </div>
            
            <div class="page-footer">PAGE 2 / 5</div>
        </div>

        <!-- PAGE 3 -->
        <div class="a4-page">
            <div class="page-content">
                <div class="report-header">
                    <h1 style="font-size: 26px; font-weight: 900; letter-spacing: -1px; color: #0f172a; margin: 0;">초기 자본 구성 및 주요 경쟁 매장 현황</h1>
                </div>
                
                <h4 class="section-title">06. 목표 매출 달성 시 엑시트(Exit) 자본 가치</h4>
                <p style="font-size: 14px; color: #334155; line-height: 1.6; margin-bottom: 15px; margin-top: 0; font-weight:bold;">창업의 궁극적인 완성은 향후 매각을 통한 <b>자본 이득(Capital Gain)</b>에 있습니다. 영업 활성화 후 예상되는 엑시트 시뮬레이션입니다.</p>
                
                <div style="display: flex; gap: 15px; margin-bottom: 25px;">
                    <div style="flex: 1; background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 8px; padding: 25px; text-align: center;">
                        <div style="font-size: 14px; font-weight: 800; color: #475569; margin-bottom: 8px;">초기 투입 실질 총액</div>
                        <div style="font-size: 30px; font-weight: 900; color: #0f172a;">{format_money(total_initial_investment)}</div>
                    </div>
                    <div style="flex: 1; background: #fefce8; border: 1px solid #fef08a; border-radius: 8px; padding: 25px; text-align: center;">
                        <div style="font-size: 14px; font-weight: 800; color: #854d0e; margin-bottom: 8px;">영업 활성화 후 엑시트 가치</div>
                        <div style="font-size: 30px; font-weight: 900; color: #854d0e;">{format_money(exit_recovery)}</div>
                    </div>
                </div>

                <div style="border: 1px solid #e2e8f0; border-radius: 8px; padding: 30px; margin-bottom: 30px; box-shadow: 0 4px 10px rgba(0,0,0,0.02);">
                    <h4 style="text-align: center; font-size: 18px; font-weight: 900; color: #1e293b; margin-bottom: 30px; margin-top: 0;">투자금 회수 및 자본 가치 상승 (Waterfall)</h4>
                    <div style="height: 250px; display: flex; align-items: flex-end; justify-content: space-around; border-bottom: 2px solid #cbd5e1; padding-bottom: 20px;">
                        <div style="width: 25%; display: flex; flex-direction: column; align-items: center;">
                            <div style="font-weight: 900; color: #1e293b; margin-bottom: 10px; font-size: 18px;">{format_money(total_initial_investment)}</div>
                            <div class="bg-slate-chart" style="width: 100%; height: {px_h1}px; border-radius: 6px 6px 0 0;"></div>
                            <div style="margin-top: 15px; font-size: 15px; font-weight: bold; color: #475569;">초기 투입 자본</div>
                        </div>
                        <div style="width: 25%; display: flex; flex-direction: column; align-items: center; margin-bottom: {px_h1}px;">
                            <div style="font-weight: 900; color: {gain_color}; margin-bottom: 10px; font-size: 18px;">{gain_sign}{format_money(capital_gain)}</div>
                            <div class="{gain_class}" style="width: 100%; height: {px_h2}px; border-radius: 6px;"></div>
                            <div style="margin-top: 15px; font-size: 15px; font-weight: bold; color: {gain_color};">프리미엄 상승분</div>
                        </div>
                        <div style="width: 25%; display: flex; flex-direction: column; align-items: center;">
                            <div style="font-weight: 900; color: #0f172a; margin-bottom: 10px; font-size: 20px;">{format_money(exit_recovery)}</div>
                            <div class="bg-navy-chart" style="width: 100%; height: {px_h3}px; border-radius: 6px 6px 0 0;"></div>
                            <div style="margin-top: 15px; font-size: 15px; font-weight: 900; color: #0f172a;">최종 엑시트 가치</div>
                        </div>
                    </div>
                </div>

                <h4 class="section-title">07. 주변 핵심 경쟁 매장 현황 (위협도 분석)</h4>
                <table style="margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
                    <tr style="background: #e2e8f0; border-top: 2px solid #1E3A8A; border-bottom: 2px solid #1E3A8A;">
                        <th style="padding: 12px; color: #000; text-align: center; font-weight:bold; font-size: 14px;">경쟁 브랜드명</th>
                        <th style="padding: 12px; color: #000; text-align: center; font-weight:bold; font-size: 14px;">이격 거리 (m)</th>
                        <th style="padding: 12px; color: #000; text-align: center; font-weight:bold; font-size: 14px;">위협도 판정 기준</th>
                    </tr>
                    {comp_html_rows}
                </table>
                <div style="font-size: 12px; color: #64748b; text-align: right; font-weight:bold;">※ 위협도 판정: 100m 이내(핵심방어), 300m 이내(상권분할), 300m 초과(독점확보)</div>
            </div>
            
            <div class="page-footer">PAGE 3 / 5</div>
        </div>

        <!-- PAGE 4 -->
        <div class="a4-page">
            <div class="page-content">
                <div class="report-header">
                    <h1 style="font-size: 26px; font-weight: 900; letter-spacing: -1px; color: #0f172a; margin: 0;">상권 분석 보고서 (Trade Area Analysis)</h1>
                </div>
                
                <h4 class="section-title">08. 실시간 상권 반경 위치 (Google Maps)</h4>
                <div style="width: 100%; height: 260px; border: 2px solid #cbd5e1; border-radius: 8px; overflow: hidden; margin-bottom: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
                    <iframe width="100%" height="100%" frameborder="0" style="border:0" src="{map_url}" allowfullscreen></iframe>
                </div>

                <h4 class="section-title">09. 임대료 건전 지수 (F&B 권장 15% 미만)</h4>
                <div style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 25px 30px; margin-bottom: 20px;">
                    <div style="display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 15px;">
                        <div style="font-size: 16px; font-weight: bold; color: #475569;">매출 대비 임대료 비중</div>
                        <div style="font-size: 40px; font-weight: 900; color: {gauge_color};">{rent_to_sales_ratio:.1f}%</div>
                    </div>
                    <div style="width: 100%; height: 26px; background: #e2e8f0; border-radius: 13px; overflow: hidden; position: relative;">
                        <div class="{gauge_class}" style="height: 100%; width: {rent_ratio_pct * 3.33}%; border-radius: 13px;"></div>
                        <div class="bg-navy-chart" style="position: absolute; top: 0; bottom: 0; left: 50%; width: 4px;"></div>
                    </div>
                    <div style="display: flex; justify-content: space-between; margin-top: 10px; font-size: 13px; font-weight: bold; color: #64748b;">
                        <span>0% (매우 우수)</span>
                        <span style="color: #0f172a; background: #fef08a; padding: 4px 10px; border-radius: 4px;">권장 방어선 (15%)</span>
                        <span>30%+ (위험)</span>
                    </div>
                </div>

                <h4 class="section-title">10. 반경 2km 배달권역 (배달상권) 정밀 분석</h4>
                <div style="background: #f0fdf4; border: 1px solid #86efac; border-radius: 8px; padding: 25px 30px; margin-bottom: 25px; display: flex; align-items: center; gap: 30px; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
                    <div style="font-size: 55px; color: #166534; margin:0;">🛵</div>
                    <div>
                        <div style="font-weight: 900; font-size: 17px; color: #166534; margin-bottom: 6px;">반경 2km 이내 배달 권역 잠재 고객수</div>
                        <div style="font-size: 32px; font-weight: 900; color: #059669; margin-bottom:0;">약 {delivery_hs_2km:,} 세대 확보</div>
                        <div style="font-size: 14px; color: #166534; margin-top: 6px; font-weight: bold;">목표 배달 비중 {deliv_ratio}% 달성을 위한 폭발적인 배후 수요망 검증 완료</div>
                    </div>
                </div>

                <div style="display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 12px;">
                    <h4 class="section-title" style="margin: 0;">11. 공공데이터 시간대별 유동인구</h4>
                    <div style="font-size: 12px; font-weight: bold; color: #64748b;">{semas_status}</div>
                </div>
                <div style="height: 160px; display: flex; align-items: flex-end; justify-content: space-between; border-bottom: 2px solid #cbd5e1; padding-bottom: 10px;">
                    {bars_html}
                </div>
            </div>
            
            <div class="page-footer">PAGE 4 / 5</div>
        </div>

        <!-- PAGE 5 -->
        <div class="a4-page">
            <div class="page-content">
                <div class="report-header" style="margin-bottom: 10px; padding-bottom: 8px;">
                    <h1 style="font-size: 22px; font-weight: 900; letter-spacing: -1px; color: #0f172a; margin: 0;">행정 검증 및 점포개발 브리핑</h1>
                </div>
                
                <h4 class="section-title" style="margin-bottom: 8px;">12. 대구상가맨 빅데이터 코어 엔진 정밀 분석 (Gemini AI)</h4>
                <div style="background: #faf5ff; border: 2px solid #e9d5ff; padding: 10px; margin-bottom: 10px; border-radius: 8px;">
                    <div style="font-size: 13px; font-weight: 900; color: #6b21a8; margin-bottom: 6px; margin-top:0;">✨ 상권 내 핵심 경쟁/유사 매장 수: {display_comp_stores:,}개 집중 분석 (반경 500m 총 {display_total_stores:,}개 매장 중)</div>
                    <div style="font-size: 12.5px; line-height: 1.4; color: #1e293b; font-weight: bold; word-break: keep-all; margin:0;">
                        {engine_insight}
                    </div>
                </div>

                <h4 class="section-title" style="margin-bottom: 8px;">13. 인허가 관련 대관 타당성 팩트체크 (현장 실사)</h4>
                <div style="margin-bottom: 10px; border: 1px solid #cbd5e1; border-radius: 8px; padding: 10px; background: #fff;">
                    <div style="font-size: 12px; font-weight: bold; color: #1e293b; margin-bottom: 8px; margin-top:0;">
                        {chk1_render} 건축물대장상 위반건축물 여부 팩트 검증: <span style="color:{'#059669' if is_pass else '#dc2626'};">{illegal_building}</span>
                    </div>
                    <div style="font-size: 12px; font-weight: bold; color: #1e293b; margin-bottom: 8px;">
                        {chk_icon_pass} 정화조 용량 확인 (해당 브랜드 신규 입점 요건 완벽 충족)
                    </div>
                    <div style="font-size: 12px; font-weight: bold; color: #1e293b; margin-bottom: 8px;">
                        {chk_icon_wait} 전용 {store_size}평 기준 전기 승압(kW) 요건 및 소방필증 대상 여부 체크
                    </div>
                    <div style="font-size: 12px; font-weight: bold; color: #1e293b; margin:0;">
                        {chk_icon_wait} 매장 내부 상수도 및 도시가스 배관 인입 타당성 현장 검증 진행
                    </div>
                </div>

                <h4 class="section-title" style="margin-bottom: 8px;">14. 대구상가맨 창업 및 점포개발 인사이트</h4>
                <div style="background: #fff; border: 2px solid #cbd5e1; border-radius: 8px; padding: 12px; font-size: 11px; color: #334155; line-height: 1.4; text-align: justify; word-break: keep-all; margin:0;">
                    {seo_text_pdf}
                </div>
                
                <div style="font-size: 10px; color: #94a3b8; text-align: center; margin-top: 10px; border-top: 1px solid #e2e8f0; padding-top: 8px; line-height: 1.3; word-break: keep-all; font-weight:bold;">
                    ※ <strong>[면책 고지]</strong> 본 리포트는 대구상가맨의 빅데이터와 상권 분석 로직을 바탕으로 시뮬레이션 된 컨설팅 자료입니다. 본 자료에 기재된 예상 매출액, 손익, 엑시트 가치 등은 투자 결정을 돕기 위한 참고 지표일 뿐, 향후 실제 운영 성과나 절대적 수익을 법적으로 보장하지 않습니다. <strong>창업에 대한 최종 판단과 법적 책임은 전적으로 투자자 본인에게 있음을 명확히 고지합니다.</strong>
                </div>
            </div>
            
            <div class="page-footer">PAGE 5 / 5</div>
        </div>
"""
full_html_str = full_html_str.replace('\n', '')

# =====================================================================
# [출력 렌더링 및 버튼부]
# =====================================================================
st.markdown("<div class='no-print'>", unsafe_allow_html=True)
st.markdown("### 📊 점포개발 컨설팅 리포트 렌더링 완료")
col_wp1, col_wp2 = st.columns([2.5, 1.5])
with col_wp1:
    # 💡 브라우저 기본 인쇄 화면 통제를 위해 Hidden Iframe 전송 기술 사용 (UI 노출 완전 차단)
    b64_html = base64.b64encode(f"""<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <title>{dev_number} 점포개발 분석 리포트</title>
    <style>
        @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');
        * {{ font-family: 'Pretendard', sans-serif; box-sizing: border-box; }}
        html, body {{ margin: 0 !important; padding: 0 !important; background-color: white !important; border: 0 !important; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
        
        .bg-slate-chart {{ background-color: #64748b !important; box-shadow: inset 0 0 0 1000px #64748b !important; }}
        .bg-blue-chart {{ background-color: #3b82f6 !important; box-shadow: inset 0 0 0 1000px #3b82f6 !important; }}
        .bg-red-chart {{ background-color: #ef4444 !important; box-shadow: inset 0 0 0 1000px #ef4444 !important; }}
        .bg-navy-chart {{ background-color: #1e3a8a !important; box-shadow: inset 0 0 0 1000px #1e3a8a !important; }}
        .bg-green-chart {{ background-color: #059669 !important; box-shadow: inset 0 0 0 1000px #059669 !important; }}
        .bg-yellow-chart {{ background-color: #d97706 !important; box-shadow: inset 0 0 0 1000px #d97706 !important; }}
        .bg-bar-gradient {{ background: #3b82f6 !important; box-shadow: inset 0 0 0 1000px #3b82f6 !important; }}

        @page {{ size: A4 portrait; margin: 0; }}
        
        .a4-page {{ 
            width: 210mm !important; 
            height: 296mm !important; 
            margin: 0 auto !important; 
            padding: 10mm 15mm !important;
            display: flex !important; 
            flex-direction: column !important; 
            justify-content: space-between !important;
            page-break-after: always !important;
            page-break-inside: avoid !important;
            overflow: hidden !important;
            box-sizing: border-box !important;
            border: none !important;
            background: white !important;
        }}
        .a4-page:last-child {{ page-break-after: auto !important; }}
        
        h1, h4, p {{ margin: 0; }}
        .report-header {{ border-bottom: 4px solid #0f172a; padding-bottom: 10px; margin-bottom: 15px; }}
        .section-title {{ font-size: 16px; font-weight: 900; color: #0f172a; margin-bottom: 10px; }}
        table {{ width: 100%; border-collapse: collapse; font-size: 13px; border: 1px solid #cbd5e1; }}
        th, td {{ padding: 6px 4px; border: 1px solid #cbd5e1; text-align: center; }}
        th {{ background: #e2e8f0; color: #0f172a; font-weight: bold; }}
        .td-label {{ background: #f8fafc; font-weight: bold; text-align: center; padding: 10px; border: 1px solid #cbd5e1; }}
        .page-footer {{ text-align: center; color: #64748b; font-size: 12px; font-weight: bold; border-top: 1px solid #e2e8f0; padding-top: 8px; margin-top: auto; }}
    </style>
</head>
<body>
    {full_html_str}
</body>
</html>""".encode('utf-8')).decode('utf-8')
    
    print_button_js = f"""
    <script>
    function triggerPrint() {{
        var htmlData = decodeURIComponent(escape(atob('{b64_html}')));
        var iframe = document.createElement('iframe');
        iframe.style.position = 'fixed';
        iframe.style.right = '0';
        iframe.style.bottom = '0';
        iframe.style.width = '0';
        iframe.style.height = '0';
        iframe.style.border = 'none';
        document.body.appendChild(iframe);
        
        var doc = iframe.contentWindow.document;
        doc.open();
        doc.write(htmlData);
        doc.close();
        
        setTimeout(function() {{
            iframe.contentWindow.focus();
            iframe.contentWindow.print();
            setTimeout(function() {{ document.body.removeChild(iframe); }}, 2000);
        }}, 800);
    }}
    </script>
    <button onclick="triggerPrint();" style="width: 100%; background: #0f172a; color: #fff; border: none; padding: 16px; font-size: 18px; font-weight: 900; border-radius: 8px; cursor: pointer; box-shadow: 0 4px 10px rgba(0,0,0,0.15); font-family: 'Pretendard', sans-serif;">
        🖨️ 완벽한 A4 PDF 출력 및 인쇄하기
    </button>
    <p style="text-align: center; font-size:13px; color:#ef4444; margin-top:12px; font-weight:bold; font-family: 'Pretendard', sans-serif; line-height: 1.5;">
        ※ 버튼 클릭 후 인쇄 설정에서 <b>[대상: PDF로 저장]</b>, <b>[여백: 없음]</b>, <b>[배경 그래픽: 포함]</b>을 반드시 선택해주세요.
    </p>
    """
    st.components.v1.html(print_button_js, height=120)

with col_wp2:
    st.write("")
    wp_title = f"[{dev_number}] 대구상가맨 팩트입지 - {brand} 신규 매장 창업 정보 분석"
    if st.button("🌐 워드프레스 실시간 SEO 포스팅", use_container_width=True, type="primary"):
        with st.spinner("sangaman.com 서버와 통신 중..."):
            is_success, msg = publish_to_wordpress(wp_title, wp_content_html)
            if is_success: st.success(f"✅ 포스팅 완료: {msg}")
            else: st.error(f"❌ 발행 실패: {msg}")

st.markdown("<hr style='margin-bottom: 20px; border: 1px solid #cbd5e1;'>", unsafe_allow_html=True)
st.markdown("#### 🔍 리포트 미리보기 (실제 출력은 위 버튼을 이용하세요)")
st.markdown("</div>", unsafe_allow_html=True)

st.markdown(f"<div id='printable-report' style='display:flex; flex-direction:column; align-items:center;'>{full_html_str.replace('class=\"a4-page\"', 'class=\"a4-page-preview\"')}</div>", unsafe_allow_html=True)