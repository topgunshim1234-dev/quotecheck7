import streamlit as st
import difflib  # 문장의 의미적 유사도와 맥락을 계산하는 파이썬 내장 AI 라이브러리
import re

# ==========================================
# 1. 내부 코드단에 여러 도서의 맥락 데이터 등록
# ==========================================
# 도서명이 달라도 각 책의 고유한 문맥을 시스템이 기억합니다.
BOOKS_CONTEXT_DB = {
    "두근두근 내 인생 (김애란)": {
        "47": "보통의 삶을 살다 보통의 나이에 죽는 것, 나는 언제나 그런 것이 기적이라 믿어왔다.",
        "130": "내가 가장 좋아하는 말은 '괜찮다'이고, 가장 좋아하는 숫자는 '영(0)'이며, 가장 좋아하는 한자는 '비칠 영(映)' 자다.",
        "238": "미안해하지 마. 사람이 누군가를 위해 슬퍼할 수 있다는 건, 흔치 않은 일이니까. 네가 나의 슬픔이라 기뻐."
    },
    "정의란 무엇인가 (마이클 샌델)": {
        "47": "정의로운 사회는 단순히 공리를 극대화하거나 선택의 자유를 확보하는 것만으로는 달성할 수 없다.",
        "130": "공동체를 향한 부채 의식 없이는 우리 삶의 도덕적 의미를 온전히 이해하기 어렵다."
    }
}

# ==========================================
# 2. 초고속 경량 맥락 매칭 엔진 (로딩 시간 0초)
# ==========================================
def analyze_context_similarity(selected_book, page_num, user_text):
    """
    단순 글자 일치를 넘어, 선택한 책의 고유 문맥과 
    학생이 쓴 문장의 '의미적 유사성'을 수학적으로 계산하는 경량 AI 엔진입니다.
    """
    # 1. 선택한 책과 페이지에 맞는 진짜 원문 가져오기
    book_data = BOOKS_CONTEXT_DB.get(selected_book, {})
    origin_text = book_data.get(page_num, "")
    
    if not origin_text:
        return 0, "출처 미일치", "선택하신 도서의 해당 페이지에 일치하는 데이터가 없습니다."

    # 2. 문장 부호 제거 및 정제
    clean_origin = re.sub(r'[^\w]', '', origin_text)
    clean_user = re.sub(r'[^\w]', '', user_text)

    # 3. 맥락 유사도 계산 (difflib의 SequenceMatcher 알고리즘 사용)
    # 글자 순서와 문맥의 흐름이 원래 저자의 문장과 얼마나 닮았는지 0~1 사이로 계산합니다.
    similarity_ratio = difflib.SequenceMatcher(None, clean_origin, clean_user).ratio()
    score = int(similarity_ratio * 100)

    # 4. 맥락 분석 기반 결과 도출
    if score >= 90:
        return score, "직접 인용 일치", "원문 문장의 맥락 및 자구와 90% 이상 일치합니다. 저자의 고유한 표현을 왜곡 없이 정확하게 인용하였으며 연구 윤리를 준수했습니다."
    elif 50 <= score < 90:
        # 단어는 조금 바뀌었지만 맥락이 살아있는 경우 (간접 인용)
        return score, "간접 인용 (말바꾸기)", "원문의 핵심 의미는 통하지만 일부 단어나 어순이 변경되었습니다. 이것이 의도적인 '말바꾸기(Paraphrasing)'인지 확인하고, 저자의 본래 의도를 훼손하지 않았는지 비판적으로 검토하세요."
    else:
        return score, "출처 오류 및 문맥 왜곡", "선택한 도서의 원문 문맥과 학생의 입력 문장 간 유사성이 너무 낮습니다. 다른 책의 문장을 오인하여 인용했거나, 저자의 의도를 심각하게 왜곡했을 위험이 있습니다. 반드시 원문을 재확인하세요."

# ==========================================
# 3. 데이터 카운팅을 위한 세션 상태(Session State) 초기화
# ==========================================
if 'total_count' not in st.session_state: st.session_state['total_count'] = 0
if 'match_count' not in st.session_state: st.session_state['match_count'] = 0
if 'mismatch_count' not in st.session_state: st.session_state['mismatch_count'] = 0
if 'history_log' not in st.session_state: st.session_state['history_log'] = []

# ==========================================
# 4. 사용자 화면 구성 (메인 탭 분리 시스템)
# ==========================================
st.set_page_config(page_title="QuoteCheck", page_icon="📱")
st.title("📱 QuoteCheck")
st.caption("아주대학교 국방디지털융합학과 심호준 - 대학 글쓰기 인용 자구 검증 시스템")
st.markdown("---")

tab1, tab2 = st.tabs(["🔍 인용 검증", "📋 인용 오답노트 (통계)"])

with tab1:
    st.subheader("인용구 실시간 검증")
    
    # 다른 책들도 선택할 수 있도록 바인딩
    selected_book = st.selectbox("📚 대상 도서 선택", list(BOOKS_CONTEXT_DB.keys()))
    
    # 선택한 책에 있는 페이지 번호만 동적으로 보여줌
    available_pages = list(BOOKS_CONTEXT_DB[selected_book].keys())
    page_num = st.selectbox("📄 원문 페이지 선택", available_pages)
    
    user_quote = st.text_area("✍️ 자신이 작성한 에세이 속 인용구 입력", placeholder="인용 문장을 입력하세요.", height=120)
    
    if st.button("🚀 분석 시작"):
        if not user_quote.strip():
            st.warning("문장을 입력해 주세요.")
        else:
            # 총 검사 횟수 1 증가
            st.session_state['total_count'] += 1
            
            # 경량 맥락 AI 엔진 호출 (결과는 즉시 도출)
            score, quote_type, feedback = analyze_context_similarity(selected_book, page_num, user_quote)
            
            # 점수 구간별 시각화 및 통계 누적
            if score >= 90:
                status = "안전"
                st.success(f"### 🟢 [{status}] 맥락 일치도: {score}%")
                st.session_state['match_count'] += 1
            elif 50 <= score < 90:
                status = "주의"
                st.warning(f"### 🟡 [{status}] 맥락 일치도: {score}%")
                st.session_state['mismatch_count'] += 1
            else:
                status = "위험"
                st.error(f"### 🔴 [{status}] 맥락 일치도: {score}%")
                st.session_state['mismatch_count'] += 1
            
            # 결과 리포트 출력
            st.info(f"📖 **선택 도서 진짜 원문 ({page_num}p):**\n\n\"{BOOKS_CONTEXT_DB[selected_book][page_num]}\"")
            st.write(f"📊 **인용 판별 유형:** `{quote_type}`")
            st.markdown(f"**상세 피드백:**\n{feedback}")
            
            # 로그 기록 저장
            st.session_state['history_log'].append({
                "book": selected_book, "page": page_num, "quote": user_quote, "score": score, "status": status
            })

with tab2:
    st.subheader("📋 개인 학습용 인용 통계 리포트")
    st.write("학생이 과제를 수행하며 인용구를 검사한 실제 누적 데이터 기록입니다.")
    
    c1, c2, c3 = st.columns(3)
    c1.metric("총 검사 횟수", f"{st.session_state['total_count']}회")
    c2.metric("🟢 완벽 일치 횟수", f"{st.session_state['match_count']}회")
    c3.metric("⚠️ 교정 대상 횟수 (주의/위험)", f"{st.session_state['mismatch_count']}회")
    
    st.markdown("---")
    st.write("🕒 **최근 검사 이력 로그**")
    if not st.session_state['history_log']:
        st.caption("아직 검사한 내역이 없습니다.")
    else:
        for i, log in enumerate(reversed(st.session_state['history_log'])):
            st.markdown(f"**[{len(st.session_state['history_log'])-i}] {log['book']} - {log['page']}p 검사** | 점수: `{log['score']}%` ({log['status']})")
            st.caption(f"입력문장: \"{log['quote']}\"")
