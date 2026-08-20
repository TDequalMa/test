import time
import streamlit as st

# 1. 페이지 기본 설정 (웹 브라우저 탭 제목, 아이콘, 레이아웃)
st.set_page_config(
    page_title="⏱️ 나만의 반응형 타이머",
    page_icon="⏱️",
    layout="centered"
)

# 2. 반응형 디자인 CSS 작성 (clamp 함수를 사용하여 기기별 글자 크기 자동 조절)
st.markdown("""
    <style>
    /* 중앙 반응형 카드 용기 스타일 */
    .timer-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        border-radius: 20px;
        padding: 2.5rem 1.5rem;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.08), 0 8px 10px -6px rgba(0, 0, 0, 0.02);
        border: 1px solid #e2e8f0;
        text-align: center;
        margin-top: 1rem;
        margin-bottom: 1.5rem;
    }

    /* clamp()를 적용한 반응형 타이머 글자 크기 (최소 3rem, 권장 12vw, 최대 5.5rem) */
    .timer-display {
        font-family: 'Courier New', Courier, monospace;
        font-size: clamp(3rem, 12vw, 5.5rem);
        font-weight: 800;
        color: #2b6cb0;
        margin: 0.5rem 0;
        line-height: 1.1;
    }

    /* 카드 내 상단 소제목 */
    .timer-subtext {
        color: #718096;
        font-size: 0.95rem;
        font-weight: 700;
        letter-spacing: 0.1em;
    }
    </style>
""", unsafe_allow_html=True)

# 3. Session State(세션 상태) 초기화
if "status" not in st.session_state:
    st.session_state.status = "IDLE"  # 타이머 상태: IDLE(대기), RUNNING(실행중), PAUSED(일시정지), FINISHED(완료)
if "input_min" not in st.session_state:
    st.session_state.input_min = 3    # 기본 분 설정값
if "input_sec" not in st.session_state:
    st.session_state.input_sec = 0    # 기본 초 설정값
if "remaining" not in st.session_state:
    st.session_state.remaining = 0.0  # 남은 시간(초 단위)
if "total_duration" not in st.session_state:
    st.session_state.total_duration = 0.0  # 전체 설정 시간(초 단위)
if "end_time" not in st.session_state:
    st.session_state.end_time = 0.0   # 종료 목표 시각 (time.monotonic 기준)

# 빠른 설정 버튼 클릭 시 호출되는 함수
def apply_preset(minutes):
    st.session_state.input_min = minutes
    st.session_state.input_sec = 0

# 타이머 제목
st.title("⏱️ 나만의 반응형 타이머")

# 실행 중이거나 일시정지 상태일 때 입력창 비활성화 여부
is_locked = st.session_state.status in ["RUNNING", "PAUSED"]

# 4. 시간 설정 입력 영역
st.subheader("⚙️ 시간 설정")
col_min, col_sec = st.columns(2)

with col_min:
    st.number_input(
        "분 (Minutes)",
        min_value=0,
        max_value=999,
        key="input_min",
        disabled=is_locked
    )

with col_sec:
    st.number_input(
        "초 (Seconds)",
        min_value=0,
        max_value=59,
        key="input_sec",
        disabled=is_locked
    )

# 5. 빠른 설정 버튼 (1분, 3분, 5분, 10분)
st.caption("⚡ 빠른 시간 설정")
q1, q2, q3, q4 = st.columns(4)
q1.button("1분", on_click=apply_preset, args=(1,), use_container_width=True, disabled=is_locked)
q2.button("3분", on_click=apply_preset, args=(3,), use_container_width=True, disabled=is_locked)
q3.button("5분", on_click=apply_preset, args=(5,), use_container_width=True, disabled=is_locked)
q4.button("10분", on_click=apply_preset, args=(10,), use_container_width=True, disabled=is_locked)

st.write("")  # 간격 조절용 여백

# 6. st.fragment 및 run_every를 활용한 타이머 화면 부분 자동 갱신
@st.fragment(run_every=1.0 if st.session_state.status == "RUNNING" else None)
def render_timer_card():
    # RUNNING 상태일 때 실시간 남은 시간 계산 (time.monotonic 활용)
    if st.session_state.status == "RUNNING":
        now = time.monotonic()
        rem = max(0.0, st.session_state.end_time - now)
        st.session_state.remaining = rem
        
        # 시간이 완료되었을 때 상태 변경
        if rem <= 0:
            st.session_state.status = "FINISHED"
            st.rerun()

    # 화면에 표시할 시간 분/초 계산
    if st.session_state.status == "IDLE":
        display_total_sec = st.session_state.input_min * 60 + st.session_state.input_sec
        progress_val = 1.0
    else:
        display_total_sec = int(st.session_state.remaining)
        if st.session_state.total_duration > 0:
            progress_val = max(0.0, min(1.0, st.session_state.remaining / st.session_state.total_duration))
        else:
            progress_val = 0.0

    # MM:SS 포맷 설정
    mins, secs = divmod(display_total_sec, 60)
    formatted_time = f"{mins:02d}:{secs:02d}"

    # 카드 UI 출력
    st.markdown(
        f"""
        <div class="timer-card">
            <div class="timer-subtext">COUNTDOWN</div>
            <div class="timer-display">{formatted_time}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # 진행률 막대
    st.progress(progress_val)

# 실시간 카운트다운 프래그먼트 렌더링
render_timer_card()

# 7. 제어 버튼 영역 (시작, 일시정지, 계속, 초기화)
st.write("")
col_btn1, col_btn2 = st.columns(2)

# 시작 / 일시정지 / 계속 버튼 제어
if st.session_state.status in ["IDLE", "FINISHED"]:
    if col_btn1.button("▶️ 시작", use_container_width=True, type="primary"):
        calc_total = st.session_state.input_min * 60 + st.session_state.input_sec
        if calc_total <= 0:
            st.error("⚠️ 0분 0초로는 타이머를 시작할 수 없습니다.")
        else:
            st.session_state.total_duration = float(calc_total)
            st.session_state.remaining = float(calc_total)
            st.session_state.end_time = time.monotonic() + float(calc_total)
            st.session_state.status = "RUNNING"
            st.rerun()

elif st.session_state.status == "RUNNING":
    if col_btn1.button("⏸️ 일시정지", use_container_width=True):
        st.session_state.remaining = max(0.0, st.session_state.end_time - time.monotonic())
        st.session_state.status = "PAUSED"
        st.rerun()

elif st.session_state.status == "PAUSED":
    if col_btn1.button("▶️ 계속", use_container_width=True, type="primary"):
        st.session_state.end_time = time.monotonic() + st.session_state.remaining
        st.session_state.status = "RUNNING"
        st.rerun()

# 초기화 버튼
if col_btn2.button("🔄 초기화", use_container_width=True, disabled=(st.session_state.status == "IDLE")):
    st.session_state.status = "IDLE"
    st.session_state.remaining = float(st.session_state.input_min * 60 + st.session_state.input_sec)
    st.rerun()

# 8. 종료 상태 시 축하 효과 표시
if st.session_state.status == "FINISHED":
    st.success("🎉 시간이 다 되었습니다! 수고하셨습니다.")
    st.balloons()
