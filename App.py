import datetime
import html
import time
from zoneinfo import ZoneInfo

import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="الجرد المسائي",
    page_icon="🌙",
    layout="centered",
)

# --- تنسيق RTL والوضع الداكن ---
st.markdown(
    """
<style>
    html, body, [class*="css"], .stApp {
        direction: rtl;
        text-align: right;
    }
    .stTextInput input, .stTextArea textarea, .stSelectbox div {
        direction: rtl;
        text-align: right;
    }
    .stRadio > div {
        flex-direction: row-reverse;
        justify-content: flex-end;
        gap: 24px;
    }
    .notice-box {
        background-color: #1e1e1e;
        padding: 14px 16px;
        border-radius: 8px;
        margin-bottom: 12px;
        border-right: 4px solid #bb86fc;
        text-align: center;
    }
    .warning-box {
        background-color: #2e1e00;
        padding: 14px 16px;
        border-radius: 8px;
        margin-bottom: 12px;
        border-right: 4px solid #ff9800;
        text-align: center;
    }
    .midnight-box {
        background-color: #26124d;
        color: #e0c3fc;
        padding: 14px 16px;
        border-radius: 8px;
        margin-bottom: 12px;
        border-right: 4px solid #bb86fc;
        text-align: center;
    }
    .prayer-box {
        background-color: #1a237e;
        color: #e8eaf6;
        padding: 12px 16px;
        border-radius: 8px;
        margin: 10px 0 14px 0;
        text-align: center;
        font-weight: bold;
        font-size: 16px;
    }
    .guide-text {
        background-color: #252525;
        color: #d0d0d0;
        padding: 10px 14px;
        border-radius: 6px;
        border-right: 3px solid #03dac6;
        font-size: 14px;
        line-height: 1.7;
        margin-bottom: 8px;
    }
    .wisdom-banner {
        background-color: #1a237e;
        color: #bb86fc;
        padding: 18px;
        border-radius: 8px;
        margin-top: 32px;
        text-align: center;
        border-right: 5px solid #5c6bc0;
        font-size: 16px;
        line-height: 1.8;
        font-style: italic;
    }
</style>
""",
    unsafe_allow_html=True,
)

# --- النواحي السبعة للعمود الثالث بكامل تعليمات الملف ---
SEVEN_ASPECTS = [
    {
        "key": "dignity",
        "title": "3.1 الكرامة",
        "guide": 'كيف أرى نفسي أو أشعر بخصوصها ("الدور الذي وكلت نفسي به"). ابدأ بجوابك بكلمة: «أنا...»',
        "placeholder": "أنا...",
    },
    {
        "key": "pride",
        "title": "3.2 الكبرياء",
        "guide": 'كيف أظن أن الآخرين يرونني أو يشعرون بسببي ("الدور الذي وكلت الآخرين به"). ابدأ جوابك بـ: «الآخرون يجب عليهم...» أو «الآخرون لا يجب عليهم...» أو «الآخرون يمكن لهم...»',
        "placeholder": "الآخرون يجب عليهم / لا يجب عليهم...",
    },
    {
        "key": "ambition",
        "title": "3.3 الطموح",
        "guide": 'ما أردته أن يحصل هنا. ابدأ جوابك بجملة: «أنا أريد...»',
        "placeholder": "أنا أريد...",
    },
    {
        "key": "personal_rel",
        "title": "3.4 علاقات شخصية",
        "guide": "قناعاتي المترسخة لكيف يجب أن تبدو هذه العلاقة (الزوجات يثقن بأزواجهن، الأم تحترم خيارات أبنائها، الأصدقاء الحقيقيون يتفقون معي دومًا).",
        "placeholder": "قناعاتي حول هذه العلاقة...",
    },
    {
        "key": "sex_rel",
        "title": "3.5 علاقات جنسية",
        "guide": 'قناعاتي الراسخة حول ما يجب أن يكون عليه الرجال والنساء الحقيقيون. ابدأ جوابك بجملة: «الرجل الحقيقي...» أو «المرأة الحقيقية...». ملاحظة: الجرد عنك وليس عنهم، لهذا الجواب يكون عن نفسك وليس عن الآخرين.',
        "placeholder": "الرجل الحقيقي / المرأة الحقيقية...",
    },
    {
        "key": "financial",
        "title": "3.6 محفظتي (أمان مادي)",
        "guide": 'يؤثر على وضعي المالي. ابدأ جوابك بجملة: «لا يجب على أحد...» أو «لا أحد يستطيع...» أو «لا يجب على الآخرين...» أو «لا يستطيع الآخرون...»',
        "placeholder": "لا يجب على أحد / لا يستطيع الآخرون...",
    },
    {
        "key": "emotional",
        "title": "3.7 أمان عاطفي",
        "guide": 'كيف قمت بوضع سعادتي النفسية بيد شخص آخر. ابدأ جوابك بجملة: «تخليت عن قوتي للآخرين حتى...»',
        "placeholder": "تخليت عن قوتي للآخرين حتى...",
    },
]

Q5_TO_11 = [
    ("q5", "5) هل ندين باعتذارٍ لأحدهم؟ *"),
    ("q6", "6) هل أخفينا أمرًا كنت بحاجة لمناقشته مع أحد؟ *"),
    ("q7", "7) هل كنا عطوفين ومحبّين للجميع؟ *"),
    ("q8", "8) هل هناك أمر كان يجب ان نفعله بصورة أفضل؟ *"),
    ("q9", "9) هل كنت نفكر في أنفسنا أغلب الوقت (التمحور حول الذات)؟ *"),
    ("q10", "10) هل فكرنا في ما يمكن أن أساهم به في تيار الحياة (فعله للاخرين)؟ *"),
    ("q11", "11) ما الذي أنا ممتن له اليوم؟ *"),
]

DEFECT_QUESTIONS = [
    ("q2", "2) هل كنا أنانيّين؟ *", "موقف أنانية"),
    ("q3", "3) هل كنا غير أمينين؟ *", "موقف عدم أمانة"),
    ("q4", "4) هل كنّا خائفين؟ *", "خوف"),
]


# --- دوال تحويل الوقت (12 ساعة بالعربي <-> 24 ساعة) ---
def format_time_12h(hhmm: str) -> str:
    try:
        h, m = map(int, str(hhmm).split(":"))
        period = "صباحاً" if h < 12 else "مساءً"
        h12 = h % 12
        if h12 == 0:
            h12 = 12
        return f"{h12}:{m:02d} {period}"
    except Exception:
        return str(hhmm)


def split_24h_to_12h(hhmm: str):
    try:
        h, m = map(int, str(hhmm).split(":"))
        period = "صباحاً" if h < 12 else "مساءً"
        h12 = h % 12
        if h12 == 0:
            h12 = 12
        return h12, m, period
    except Exception:
        return 8, 0, "مساءً"


def combine_12h_to_24h(h12: int, m: int, period: str) -> str:
    if period == "صباحاً":
        h24 = 0 if h12 == 12 else h12
    else:
        h24 = 12 if h12 == 12 else h12 + 12
    return f"{h24:02d}:{m:02d}"


# --- دوال التحقق التلقائي من المنطقة الزمنية (المتصفح مقابل الـ IP) ---
def get_browser_timezone() -> str:
    return getattr(st.context, "timezone", None) or ""


def get_client_ip() -> str:
    try:
        headers = st.context.headers
        xff = headers.get("X-Forwarded-For") or headers.get("x-forwarded-for") or ""
        if xff:
            return xff.split(",")[0].strip()
        return (headers.get("X-Real-Ip") or headers.get("x-real-ip") or "").strip()
    except Exception:
        return ""


@st.cache_data(ttl=600, show_spinner=False)
def fetch_ip_timezone_info(ip: str):
    try:
        r = requests.get(f"https://ipwho.is/{ip}", timeout=6)
        data = r.json()
        if data.get("success") and data.get("timezone"):
            return {
                "timezone": data["timezone"].get("id", ""),
                "offset": int(data["timezone"].get("offset", 0)),
            }
    except Exception:
        pass

    try:
        r = requests.get(
            f"http://ip-api.com/json/{ip}?fields=status,timezone,offset",
            timeout=6,
        )
        data = r.json()
        if data.get("status") == "success":
            return {
                "timezone": data.get("timezone", ""),
                "offset": int(data.get("offset", 0)),
            }
    except Exception:
        pass

    return None


def verify_timezone_match(browser_tz: str) -> tuple[bool, str]:
    if not browser_tz:
        return False, "تعذر اكتشاف منطقتك الزمنية تلقائياً من المتصفح. يرجى تحديث الصفحة أو السماح بمشاركة التوقيت."

    ip = get_client_ip()
    if not ip or ip in ("127.0.0.1", "::1") or ip.startswith(("10.", "192.168.")):
        return True, ""

    ip_info = fetch_ip_timezone_info(ip)
    if not ip_info:
        return False, "تعذر التحقق من موقع اتصالك بالإنترنت حالياً. يرجى تحديث الصفحة والمحاولة مرة أخرى."

    try:
        browser_offset = int(
            datetime.datetime.now(ZoneInfo(browser_tz)).utcoffset().total_seconds()
        )
    except Exception:
        return False, "المنطقة الزمنية لجهازك غير صالحة."

    if browser_offset != ip_info["offset"]:
        return (
            False,
            "⛔ تم رفض الدخول: المنطقة الزمنية لجهازك لا تطابق موقع اتصالك بالإنترنت. "
            "يرجى تفعيل «التوقيت التلقائي» في إعدادات جهازك وإيقاف أي VPN، ثم تحديث الصفحة.",
        )

    return True, ""


# --- دوال الاتصال بالخادم ---
def call_apps_script(payload: dict) -> dict:
    if "API_TOKEN" in st.secrets:
        payload["api_token"] = st.secrets["API_TOKEN"]
    resp = requests.post(st.secrets["APPS_SCRIPT_URL"], json=payload, timeout=30)
    resp.raise_for_status()
    return resp.json()


def render_countdown_timer(seconds_left: int, mode: str = "closing"):
    seconds_left = max(0, int(seconds_left))
    if mode == "closing":
        title_txt = "⏳ الوقت المتبقي لإغلاق البوابة (رفض صارم عند 00:00:00)"
        expired_txt = "⛔ انتهى الوقت — تم إغلاق البوابة (لن يُقبل الإرسال)"
    else:
        title_txt = "🔒 البوابة مغلقة حالياً — ستفتح بعد"
        expired_txt = "✅ البوابة مفتوحة الآن! اضغط زر تحديث الحالة للدخول"

    timer_html = f"""
    <!DOCTYPE html>
    <html dir="rtl">
    <head>
      <meta charset="utf-8">
      <style>
        body {{
          margin: 0;
          padding: 0;
          background: transparent;
          font-family: 'Segoe UI', Tahoma, sans-serif;
          direction: rtl;
        }}
        #box {{
          border-radius: 10px;
          padding: 14px 18px;
          text-align: center;
          transition: all 0.4s ease;
          border: 1px solid #03dac6;
          background-color: #162221;
          color: #e0f2f1;
        }}
        #title {{
          font-size: 14px;
          margin-bottom: 6px;
          opacity: 0.9;
        }}
        #clock {{
          font-size: 28px;
          font-weight: bold;
          letter-spacing: 2px;
          font-family: 'Courier New', monospace;
          direction: ltr;
          display: inline-block;
        }}
      </style>
    </head>
    <body>
      <div id="box">
        <div id="title">{title_txt}</div>
        <div id="clock">--:--:--</div>
      </div>
      <script>
        var remaining = {seconds_left};
        var mode = "{mode}";
        var box = document.getElementById("box");
        var titleEl = document.getElementById("title");
        var clockEl = document.getElementById("clock");

        function pad(n) {{ return n < 10 ? "0" + n : "" + n; }}

        function updateDisplay() {{
          if (remaining <= 0) {{
            clockEl.textContent = "00:00:00";
            titleEl.textContent = "{expired_txt}";
            if (mode === "closing") {{
              box.style.backgroundColor = "#4a0000";
              box.style.borderColor = "#cf6679";
              box.style.color = "#ffcdd2";
            }} else {{
              box.style.backgroundColor = "#1b5e20";
              box.style.borderColor = "#4caf50";
              box.style.color = "#c8e6c9";
            }}
            return;
          }}

          var hrs = Math.floor(remaining / 3600);
          var mins = Math.floor((remaining % 3600) / 60);
          var secs = remaining % 60;
          clockEl.textContent = pad(hrs) + ":" + pad(mins) + ":" + pad(secs);

          if (mode === "closing") {{
            if (remaining <= 300) {{
              box.style.backgroundColor = "#4a0000";
              box.style.borderColor = "#cf6679";
              box.style.color = "#ffcdd2";
            }} else if (remaining <= 900) {{
              box.style.backgroundColor = "#3b2200";
              box.style.borderColor = "#ff9800";
              box.style.color = "#ffe0b2";
            }} else {{
              box.style.backgroundColor = "#162221";
              box.style.borderColor = "#03dac6";
              box.style.color = "#e0f2f1";
            }}
          }} else {{
            box.style.backgroundColor = "#26124d";
            box.style.borderColor = "#bb86fc";
            box.style.color = "#e0c3fc";
          }}
        }}

        updateDisplay();
        var timer = setInterval(function() {{
          remaining--;
          updateDisplay();
          if (remaining <= 0) {{
            clearInterval(timer);
          }}
        }}, 1000);
      </script>
    </body>
    </html>
    """
    components.html(timer_html, height=96)


def init_state():
    defaults = {
        "authenticated": False,
        "user_email": "",
        "user_name": "",
        "user_tz": "",
        "inventory_count": 0,
        "already_submitted_today": False,
        "inventory_date": "",
        "gate_status": None,
        "gate_deadline_ts": None,
        "login_gate_status": None,
        "login_gate_ts": None,
        "admin_logged_in": False,
        "q1_ids": [0],
        "q1_next_id": 1,
        "q2_ids": [0],
        "q2_next_id": 1,
        "q3_ids": [0],
        "q3_next_id": 1,
        "q4_ids": [0],
        "q4_next_id": 1,
        "submitted_success": False,
        "submitted_relapsed": False,
        "submitted_message": "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_state()


def add_item(prefix: str):
    nid = st.session_state[f"{prefix}_next_id"]
    st.session_state[f"{prefix}_ids"].append(nid)
    st.session_state[f"{prefix}_next_id"] = nid + 1


def remove_item(prefix: str, item_id: int):
    if len(st.session_state[f"{prefix}_ids"]) > 1:
        st.session_state[f"{prefix}_ids"].remove(item_id)


def esc(text: str) -> str:
    return html.escape(str(text or "")).replace("\n", "<br>")


# --- ترويسة الموقع ---
st.title("🌙 الجرد المسائي")
st.markdown(
    "<p style='text-align:center; color:#a0a0a0; font-style:italic;'>حينما نسكن في المساء نبدأ في مراجعة يومنا</p>",
    unsafe_allow_html=True,
)

tab_form, tab_admin = st.tabs(["📝 الجرد المسائي", "🔐 لوحة تحكم المدير"])

# =========================================================
# تبويب 1: بوابة الدخول + نموذج الجرد المسائي
# =========================================================
with tab_form:
    if st.session_state.submitted_success:
        if st.session_state.submitted_relapsed:
            st.warning(st.session_state.submitted_message)
        else:
            st.success(st.session_state.submitted_message)
            st.balloons()
        if st.button("العودة إلى صفحة الدخول"):
            st.session_state.submitted_success = False
            st.session_state.submitted_relapsed = False
            st.session_state.authenticated = False
            st.session_state.login_gate_status = None
            st.rerun()

    elif not st.session_state.authenticated:
        detected_tz = get_browser_timezone()
        tz_ok, tz_err = verify_timezone_match(detected_tz)

        if not tz_ok:
            st.error(tz_err)
            if st.button("🔄 إعادة التحقق", use_container_width=True):
                st.session_state.login_gate_status = None
                st.rerun()
        else:
            if st.session_state.login_gate_status is None:
                try:
                    g_res = call_apps_script({"action": "get_gate_status", "timezone": detected_tz})
                    if g_res.get("success"):
                        st.session_state.login_gate_status = g_res["gate_status"]
                        st.session_state.login_gate_ts = time.time()
                except Exception as e:
                    st.error(f"تعذر التحقق من حالة البوابة: {e}")

            gs = st.session_state.login_gate_status
            if gs:
                open_t = format_time_12h(gs.get("open_time", "20:00"))
                close_t = format_time_12h(gs.get("close_time", "00:30"))
                override_m = gs.get("override_mode", "auto")
                elapsed = int(time.time() - (st.session_state.login_gate_ts or time.time()))

                st.markdown(
                    '<div class="warning-box">هذا النموذج مخصص للأعضاء المصرح لهم فقط — سيتم التحقق من البريد الإلكتروني قبل فتح الجرد</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f'<div class="midnight-box">أوقات فتح البوابة حسب منطقتك الزمنية: من <strong>{open_t}</strong> حتى <strong>{close_t}</strong></div>',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    '<div class="notice-box">سيتم إرسال نسخة من إجاباتك إلى بريدك الإلكتروني مع نسخة (CC) إلى: <strong>أمير ورامي</strong></div>',
                    unsafe_allow_html=True,
                )

                if not gs.get("is_open"):
                    if override_m == "force_closed":
                        st.error("🔒 البوابة مغلقة حالياً بشكل استثنائي من قِبل الإدارة.")
                    else:
                        secs_to_open = max(0, int(gs.get("seconds_until_open") or 0) - elapsed)
                        render_countdown_timer(secs_to_open, mode="opening")

                    if st.button("🔄 تحديث حالة البوابة", use_container_width=True):
                        st.session_state.login_gate_status = None
                        st.rerun()
                else:
                    if override_m == "force_open":
                        st.info("🔓 البوابة مفتوحة حالياً بشكل استثنائي من قِبل الإدارة.")
                    else:
                        rem_secs = max(0, int(gs.get("remaining_seconds") or 0) - elapsed)
                        render_countdown_timer(rem_secs, mode="closing")

                    st.caption(f"المنطقة الزمنية المكتشفة والمتحقق منها: `{detected_tz}`")
                    login_email = st.text_input("البريد الإلكتروني المسجل *", placeholder="example@gmail.com")
                    if st.button("دخول إلى الجرد المسائي", type="primary", use_container_width=True):
                        if not login_email.strip():
                            st.error("يرجى إدخال بريدك الإلكتروني أولاً.")
                        else:
                            with st.spinner("جاري التحقق من التصريح والوقت..."):
                                try:
                                    res = call_apps_script(
                                        {
                                            "action": "check_auth",
                                            "email": login_email.strip().lower(),
                                            "timezone": detected_tz,
                                        }
                                    )
                                    if res.get("success") and res.get("authorized"):
                                        st.session_state.authenticated = True
                                        st.session_state.user_email = res["email"]
                                        st.session_state.user_name = res["name"]
                                        st.session_state.user_tz = detected_tz
                                        st.session_state.inventory_count = int(res.get("inventory_count", 0))
                                        st.session_state.already_submitted_today = bool(
                                            res.get("already_submitted_today", False)
                                        )
                                        st.session_state.inventory_date = res.get("inventory_date", "")
                                        st.session_state.gate_status = res.get("gate_status", {})
                                        rem = st.session_state.gate_status.get("remaining_seconds")
                                        st.session_state.gate_deadline_ts = (
                                            time.time() + int(rem) if rem is not None else None
                                        )
                                        st.rerun()
                                    else:
                                        if res.get("gate_status"):
                                            st.session_state.login_gate_status = res["gate_status"]
                                            st.session_state.login_gate_ts = time.time()
                                        st.error(res.get("message", "تعذر تسجيل الدخول."))
                                except Exception as e:
                                    st.error(f"حدث خطأ أثناء الاتصال بالخادم: {e}")

    else:
        c_info, c_out = st.columns([4, 1])
        with c_info:
            st.success(
                f"أهلاً بك يا **{st.session_state.user_name}** ({st.session_state.user_email}) | "
                f"📊 رصيد جرودك: **{st.session_state.inventory_count}** | التوقيت: `{st.session_state.user_tz}`"
            )
        with c_out:
            if st.button("خروج", use_container_width=True):
                st.session_state.authenticated = False
                st.session_state.login_gate_status = None
                st.rerun()

        if st.session_state.already_submitted_today:
            st.warning(
                f"⚠️ **تنبيه تكرار لنفس الليلة ({st.session_state.inventory_date}):** "
                "لديك جرد مُرسل بالفعل لهذه الليلة. في حال إرسال جرد جديد، سيتم **حذف جردك السابق نهائياً** "
                "واستبداله بالجديد، مع بقاء مواعيد البوابة وموعد التسليم القادم دون أي تغيير."
            )

        gs_active = st.session_state.gate_status or {}
        if gs_active.get("override_mode") == "force_open":
            st.info("🔓 البوابة مفتوحة بشكل استثنائي من الإدارة.")
        elif st.session_state.gate_deadline_ts is not None:
            current_rem = max(0, int(st.session_state.gate_deadline_ts - time.time()))
            render_countdown_timer(current_rem, mode="closing")

        st.divider()

        # -----------------------------------------------------
        # السؤال 1: الاستياء التفصيلي (متعدد + النواحي السبعة)
        # -----------------------------------------------------
        q1_ans = st.radio(
            "1) هل كنا مستائين؟ *",
            ["لا", "نعم"],
            index=None,
            horizontal=True,
            key="q1_main",
        )

        q1_resentments_data = []
        if q1_ans == "نعم":
            st.markdown(
                '<div class="prayer-box">«يا الله ساعدني لأرى الحقيقة حول استيائي»<br><span style="font-size:13px; font-weight:normal;">جرد الاستياء التفصيلي (الكذبة التي أقولها لنفسي)</span></div>',
                unsafe_allow_html=True,
            )

            for idx, rid in enumerate(st.session_state.q1_ids, start=1):
                with st.container(border=True):
                    hdr_col, del_col = st.columns([5, 1])
                    with hdr_col:
                        st.subheader(f"الاستياء #{idx}")
                    with del_col:
                        if len(st.session_state.q1_ids) > 1:
                            if st.button("حذف", key=f"del_q1_{rid}", use_container_width=True):
                                remove_item("q1", rid)
                                st.rerun()

                    st.markdown("**1. العمود الأول — ضحية الاستياء (راجع الكتاب الكبير صفحة 42)**")
                    c1_type = st.radio(
                        "نوع محط الاستياء *",
                        ["شخص", "مبدأ", "مؤسسة"],
                        index=None,
                        horizontal=True,
                        key=f"q1_{rid}_c1_type",
                    )
                    c1_target = st.text_input(
                        "أنا مستاء من (اسم الشخص أو المبدأ أو المؤسسة) *",
                        key=f"q1_{rid}_c1_target",
                    )

                    st.markdown("**2. العمود الثاني — السبب (راجع الكتاب الكبير صفحة 42)**")
                    c2_reason = st.text_area(
                        "وصف الموقف / السبب *",
                        key=f"q1_{rid}_c2_reason",
                        height=90,
                    )

                    st.markdown("**3. العمود الثالث — مسرح الأكاذيب (كيف يؤثر الاستياء؟)**")
                    st.markdown(
                        '<div class="guide-text">راجع الكتاب الكبير الصفحات 42، 43، و44، لاحظ جملة «درسنا ذلك بتأنٍ». ادرس كل ناحية من النواحي السبعة أدناه وحدد بوعي هل أثّر عليها هذا الاستياء لتكشف الخوف الكامن خلفها.</div>',
                        unsafe_allow_html=True,
                    )

                    aspects_result = []
                    for asp in SEVEN_ASPECTS:
                        akey = asp["key"]
                        st.markdown(f"**{asp['title']}**")
                        st.markdown(f'<div class="guide-text">{asp["guide"]}</div>', unsafe_allow_html=True)
                        affected = st.radio(
                            f"هل أثّر هذا الاستياء على ({asp['title']})؟ *",
                            ["لا", "نعم"],
                            index=None,
                            horizontal=True,
                            key=f"q1_{rid}_asp_{akey}_yn",
                        )
                        impact_txt = ""
                        fear_txt = ""
                        if affected == "نعم":
                            impact_txt = st.text_area(
                                f"كيف يؤثر في {asp['title']}؟ *",
                                placeholder=asp["placeholder"],
                                key=f"q1_{rid}_asp_{akey}_impact",
                                height=75,
                            )
                            fear_txt = st.text_area(
                                f"ما الخوف المرتبط بـ {asp['title']}؟ *",
                                key=f"q1_{rid}_asp_{akey}_fear",
                                height=70,
                            )
                        aspects_result.append(
                            {
                                "title": asp["title"],
                                "affected": affected,
                                "impact": impact_txt,
                                "fear": fear_txt,
                            }
                        )

                    st.markdown('<div class="prayer-box">«يا الله ساعدني لأرى الحقيقة» — الحقيقة التي أهرب منها</div>', unsafe_allow_html=True)
                    st.markdown("**العمود 3.5 — استعادة الوعي (الإدراك)**")
                    c35_realization = ""
                    if c1_type in ("مبدأ", "مؤسسة"):
                        st.info("هذا العمود مرتبط بالأشخاص فحسب، وتم تجاوزه تلقائياً لأن محط الاستياء ليس شخصاً.")
                    else:
                        st.markdown(
                            '<div class="guide-text">كيف قمت بالأمور التي استأت منها في العمود الثاني للشخص الذي كتبت اسمه في العمود الأول و/أو للآخرين؟ راجع الكتاب الكبير صفحة 43: «كانت هذه سبيلنا: أدركنا أن كل من أساء إلينا ربما كان مريضًا من الجانب الروحاني... مثل غيرهم».</div>',
                            unsafe_allow_html=True,
                        )
                        c35_realization = st.text_area(
                            "الإدراك (مطلوب عندما يكون محط الاستياء شخصاً) *",
                            key=f"q1_{rid}_c35",
                            height=90,
                        )

                    st.markdown("**4. العمود الرابع — الحقيقة التي أهرب منها (راجع الكتاب الكبير صفحة 44)**")
                    st.markdown(
                        '<div class="guide-text">تجاهل الشخص الآخر كليًّا، هذا جردك وليس جردهم. انظر إلى الأمور التي تقوم بها للتمسك بالاستياء وحماية نفسك ومنظرك (أنا أتحاشى، أنا أنم، أنا أصرخ). ابقَ مركزًا على ما أبصرته من العمود الأول وحتى الإدراك.</div>',
                        unsafe_allow_html=True,
                    )
                    c4_self_seeking = st.text_area(
                        "4.1 محبًّا لذاتي — ماذا فعلت؟ أين كنت لألام؟ (أفعالي الأنانية هي: قم بوصف سلوكك الأناني) *",
                        key=f"q1_{rid}_c4_self_seeking",
                        height=80,
                    )
                    c4_selfish = st.text_area(
                        "4.2 أناني — كيف كان تفكيري الأناني أثناء تلك الأفعال؟ (نزعاتي الأنانية هي: صف طريقة تفكيرك وشعورك) *",
                        key=f"q1_{rid}_c4_selfish",
                        height=80,
                    )
                    c4_dishonest = st.text_area(
                        "4.3 غير مخلص — ما الأكاذيب والأوهام التي كنت أقولها لنفسي؟ (كنت في الوهم أن...) *",
                        key=f"q1_{rid}_c4_dishonest",
                        height=80,
                    )
                    st.markdown(
                        '<div class="guide-text">المخاوف تدفع الأوهام التي تنتج النزعة الكامنة وراء الأفعال. طبّق نص الكتاب الكبير صفحة 40: «بالاندفاع وراء مئات الأشكال من الخوف والتوهم وحب النفس والإشفاق على الذات». وادرس إن كانت هناك مخاوف أخرى أو نقيض كل خوف لإضافتها لقائمة المخاوف (صفحة 44).</div>',
                        unsafe_allow_html=True,
                    )
                    c4_frightened = st.text_area(
                        "4.4 خائف — ما المخاوف التي دفعت الأوهام أعلاه (وتطبيق نص صفحة 40 وأي مخاوف إضافية أو نقيضها)؟ *",
                        key=f"q1_{rid}_c4_frightened",
                        height=95,
                    )

                    st.markdown("**5. العمود الخامس — الأضرار**")
                    c5_harms = st.text_area(
                        "هل أرى أي ضرر سببته؟ انظر حول الاستياء أيضًا (والدين، أصدقاء، صاحب العمل) *",
                        key=f"q1_{rid}_c5_harms",
                        height=80,
                    )

                    q1_resentments_data.append(
                        {
                            "idx": idx,
                            "c1_type": c1_type,
                            "c1_target": c1_target,
                            "c2_reason": c2_reason,
                            "aspects": aspects_result,
                            "c35_realization": c35_realization,
                            "c4_self_seeking": c4_self_seeking,
                            "c4_selfish": c4_selfish,
                            "c4_dishonest": c4_dishonest,
                            "c4_frightened": c4_frightened,
                            "c5_harms": c5_harms,
                        }
                    )

            if st.button("➕ إضافة استياء آخر", key="add_q1_btn"):
                add_item("q1")
                st.rerun()

        st.divider()

        # -----------------------------------------------------
        # الأسئلة 2 و 3 و 4 (متعددة أيضاً)
        # -----------------------------------------------------
        defects_answers = {}
        defects_entries = {}

        for q_key, q_label, item_title in DEFECT_QUESTIONS:
            ans = st.radio(q_label, ["لا", "نعم"], index=None, horizontal=True, key=f"{q_key}_main")
            defects_answers[q_key] = ans
            entries_list = []

            if ans == "نعم":
                for idx, eid in enumerate(st.session_state[f"{q_key}_ids"], start=1):
                    with st.container(border=True):
                        h_col, d_col = st.columns([5, 1])
                        with h_col:
                            st.markdown(f"**{item_title} #{idx}**")
                        with d_col:
                            if len(st.session_state[f"{q_key}_ids"]) > 1:
                                if st.button("حذف", key=f"del_{q_key}_{eid}", use_container_width=True):
                                    remove_item(q_key, eid)
                                    st.rerun()

                        sit = st.text_area("وصف الموقف *", key=f"{q_key}_{eid}_sit", height=75)
                        role = st.text_area("دورك في الخطأ *", key=f"{q_key}_{eid}_role", height=75)
                        next_act = st.text_area("الفعل الصحيح التالي *", key=f"{q_key}_{eid}_next", height=75)
                        entries_list.append({"idx": idx, "sit": sit, "role": role, "next": next_act})

                if st.button(f"➕ إضافة {item_title} آخر", key=f"add_{q_key}_btn"):
                    add_item(q_key)
                    st.rerun()

            defects_entries[q_key] = entries_list

        st.divider()

        # -----------------------------------------------------
        # الأسئلة 5 إلى 11 (إجبارية)
        # -----------------------------------------------------
        text_answers = {}
        for q_key, q_label in Q5_TO_11:
            text_answers[q_key] = st.text_area(q_label, key=q_key, height=80)

        st.divider()

        # -----------------------------------------------------
        # الأسئلة 12 إلى 15 (كلها إجبارية)
        # -----------------------------------------------------
        q12_ans = st.radio(
            "12) هل حضرت اجتماع اليوم وخدمت فيه؟ هل عملت مع الآخرين؟ *",
            ["نعم", "لا"],
            index=None,
            horizontal=True,
            key="q12_main",
        )
        if q12_ans == "لا":
            st.error('تنبيه: لا يمكن تقديم الجرد إلا إذا كانت إجابة السؤال 12 بـ "نعم".')

        q13_ans = st.radio(
            "13) هل شاركت 3 مرات اليوم؟ *",
            ["نعم", "لا"],
            index=None,
            horizontal=True,
            key="q13_main",
        )
        if q13_ans == "لا":
            st.error('تنبيه: لا يمكن تقديم الجرد إلا إذا كانت إجابة السؤال 13 بـ "نعم".')

        q14_ans = st.radio(
            "14) هل مارست الشهوة بأي شكل اليوم؟ *",
            ["لا", "نعم"],
            index=None,
            horizontal=True,
            key="q14_main",
        )
        if q14_ans == "نعم":
            st.warning(
                "⚠️ لو كان الجواب نعم، فسيتم حفظ هذا الجرد وتعليق التوجيه آلياً لمدة شهر رصانة متواصل (30 يوماً)، "
                "على أن يبدأ عدّاد الجرود من الصفر عند عودتك."
            )

        q15_ans = st.text_area(
            "15) قم بكتابة اشتهاءاتك غير المتعمدة التي حصلت اليوم (إجباري — اكتب «لا يوجد» إن لم تحصل) *",
            key="q15_main",
            height=90,
        )

        st.divider()

        confirm_replace = True
        if st.session_state.already_submitted_today:
            confirm_replace = st.checkbox(
                "أؤكد علمي بأن إرسال هذا الجرد سيحذف جردي السابق لهذه الليلة ويستبدله بالجديد دون أي تغيير في مواعيد التسليم."
            )

        # -----------------------------------------------------
        # التحقق الشامل والإرسال (رفض صارم عند انتهاء الوقت)
        # -----------------------------------------------------
        if st.button("إرسال الجرد المسائي", type="primary", use_container_width=True):
            current_tz = get_browser_timezone() or st.session_state.user_tz
            tz_ok_submit, tz_err_submit = verify_timezone_match(current_tz)

            if not tz_ok_submit:
                st.error(tz_err_submit)
            elif st.session_state.already_submitted_today and not confirm_replace:
                st.error("يرجى تأكيد مربع استبدال الجرد السابق لهذه الليلة قبل الإرسال.")
            else:
                errors = []

                if not q1_ans:
                    errors.append("السؤال 1 (هل كنا مستائين؟)")
                elif q1_ans == "نعم":
                    for r in q1_resentments_data:
                        tag = f"الاستياء #{r['idx']}"
                        if not r["c1_type"]:
                            errors.append(f"{tag}: نوع محط الاستياء (شخص/مبدأ/مؤسسة)")
                        if not r["c1_target"].strip():
                            errors.append(f"{tag}: العمود الأول (أنا مستاء من)")
                        if not r["c2_reason"].strip():
                            errors.append(f"{tag}: العمود الثاني (السبب)")

                        any_yes = False
                        for a in r["aspects"]:
                            if not a["affected"]:
                                errors.append(f"{tag}: الإجابة بنعم/لا على ناحية ({a['title']})")
                            elif a["affected"] == "نعم":
                                any_yes = True
                                if not a["impact"].strip():
                                    errors.append(f"{tag}: كيف يؤثر الاستياء في ({a['title']})")
                                if not a["fear"].strip():
                                    errors.append(f"{tag}: الخوف المرتبط بـ ({a['title']})")
                        if not any_yes:
                            errors.append(f"{tag}: يجب اختيار «نعم» لناحية واحدة على الأقل في العمود الثالث")

                        if r["c1_type"] == "شخص" and not r["c35_realization"].strip():
                            errors.append(f"{tag}: العمود 3.5 (الإدراك)")

                        if not r["c4_self_seeking"].strip():
                            errors.append(f"{tag}: العمود الرابع — محبًّا لذاتي")
                        if not r["c4_selfish"].strip():
                            errors.append(f"{tag}: العمود الرابع — أناني")
                        if not r["c4_dishonest"].strip():
                            errors.append(f"{tag}: العمود الرابع — غير مخلص")
                        if not r["c4_frightened"].strip():
                            errors.append(f"{tag}: العمود الرابع — خائف")
                        if not r["c5_harms"].strip():
                            errors.append(f"{tag}: العمود الخامس — الأضرار")

                for q_key, _, item_title in DEFECT_QUESTIONS:
                    q_num = q_key[1:]
                    if not defects_answers[q_key]:
                        errors.append(f"السؤال {q_num}")
                    elif defects_answers[q_key] == "نعم":
                        for ent in defects_entries[q_key]:
                            if not ent["sit"].strip() or not ent["role"].strip() or not ent["next"].strip():
                                errors.append(f"السؤال {q_num} ({item_title} #{ent['idx']}): يجب إكمال الحقول الثلاثة")

                for q_key, _ in Q5_TO_11:
                    if not text_answers[q_key].strip():
                        errors.append(f"السؤال {q_key[1:]}")

                if not q12_ans:
                    errors.append("السؤال 12")
                elif q12_ans != "نعم":
                    errors.append('السؤال 12 يجب أن تكون إجابته "نعم" لتقديم الجرد')

                if not q13_ans:
                    errors.append("السؤال 13")
                elif q13_ans != "نعم":
                    errors.append('السؤال 13 يجب أن تكون إجابته "نعم" لتقديم الجرد')

                if not q14_ans:
                    errors.append("السؤال 14")

                if not q15_ans.strip():
                    errors.append("السؤال 15")

                if errors:
                    st.error("يرجى استكمال النواقص التالية قبل الإرسال:\n- " + "\n- ".join(errors))
                else:
                    q1_formatted_parts = []
                    q1_html_parts = []
                    if q1_ans == "نعم":
                        for r in q1_resentments_data:
                            asp_lines = []
                            asp_html = []
                            for a in r["aspects"]:
                                if a["affected"] == "نعم":
                                    asp_lines.append(f"  - {a['title']}:\n    التأثير: {a['impact']}\n    الخوف: {a['fear']}")
                                    asp_html.append(
                                        f"<div style='margin:6px 0; padding:8px; background:#252525; border-radius:6px;'>"
                                        f"<strong style='color:#03dac6;'>{esc(a['title'])}</strong><br>"
                                        f"<strong>التأثير:</strong> {esc(a['impact'])}<br>"
                                        f"<strong>الخوف:</strong> {esc(a['fear'])}</div>"
                                    )
                            c35_line = (
                                f"العمود 3.5 (الإدراك): {r['c35_realization']}"
                                if r["c1_type"] == "شخص"
                                else "العمود 3.5 (الإدراك): لا ينطبق (ليس شخصاً)"
                            )
                            q1_formatted_parts.append(
                                f"=== استياء #{r['idx']} ===\n"
                                f"العمود 1 ({r['c1_type']}): {r['c1_target']}\n"
                                f"العمود 2 (السبب): {r['c2_reason']}\n"
                                f"العمود 3 (النواحي المؤثرة):\n" + "\n".join(asp_lines) + "\n"
                                f"{c35_line}\n"
                                f"العمود 4:\n"
                                f"  - محباً لذاتي: {r['c4_self_seeking']}\n"
                                f"  - أناني: {r['c4_selfish']}\n"
                                f"  - غير مخلص: {r['c4_dishonest']}\n"
                                f"  - خائف: {r['c4_frightened']}\n"
                                f"العمود 5 (الأضرار): {r['c5_harms']}"
                            )
                            q1_html_parts.append(
                                f"<div style='margin-top:10px; padding:12px; background:#181818; border:1px solid #444; border-radius:8px;'>"
                                f"<div style='color:#03dac6; font-weight:bold; margin-bottom:6px;'>استياء #{r['idx']}</div>"
                                f"<p><strong>العمود 1 ({esc(r['c1_type'])}):</strong> {esc(r['c1_target'])}</p>"
                                f"<p><strong>العمود 2 (السبب):</strong> {esc(r['c2_reason'])}</p>"
                                f"<p><strong>العمود 3 (مسرح الأكاذيب):</strong></p>{''.join(asp_html)}"
                                f"<p><strong>{esc(c35_line.split(':')[0])}:</strong> {esc(r['c35_realization'] if r['c1_type'] == 'شخص' else 'لا ينطبق (ليس شخصاً)')}</p>"
                                f"<p><strong>العمود 4 — محباً لذاتي:</strong> {esc(r['c4_self_seeking'])}</p>"
                                f"<p><strong>العمود 4 — أناني:</strong> {esc(r['c4_selfish'])}</p>"
                                f"<p><strong>العمود 4 — غير مخلص:</strong> {esc(r['c4_dishonest'])}</p>"
                                f"<p><strong>العمود 4 — خائف:</strong> {esc(r['c4_frightened'])}</p>"
                                f"<p><strong>العمود 5 (الأضرار):</strong> {esc(r['c5_harms'])}</p>"
                                f"</div>"
                            )

                    payload = {
                        "action": "submit_form",
                        "email": st.session_state.user_email,
                        "timezone": current_tz,
                        "q1": q1_ans,
                        "q1_formatted": "\n\n".join(q1_formatted_parts),
                        "q1_html": "".join(q1_html_parts),
                        "q12": q12_ans,
                        "q13": q13_ans,
                        "q14": q14_ans,
                        "q15": q15_ans.strip(),
                    }

                    for q_key, _, item_title in DEFECT_QUESTIONS:
                        payload[q_key] = defects_answers[q_key]
                        if defects_answers[q_key] == "نعم":
                            txt_parts = []
                            htm_parts = []
                            for ent in defects_entries[q_key]:
                                txt_parts.append(
                                    f"--- {item_title} #{ent['idx']} ---\n"
                                    f"وصف الموقف: {ent['sit']}\n"
                                    f"دورك في الخطأ: {ent['role']}\n"
                                    f"الفعل الصحيح التالي: {ent['next']}"
                                )
                                htm_parts.append(
                                    f"<div style='margin-top:8px; padding:10px; background:#181818; border:1px solid #444; border-radius:6px;'>"
                                    f"<strong style='color:#03dac6;'>{esc(item_title)} #{ent['idx']}</strong><br>"
                                    f"<strong>وصف الموقف:</strong> {esc(ent['sit'])}<br>"
                                    f"<strong>دورك في الخطأ:</strong> {esc(ent['role'])}<br>"
                                    f"<strong>الفعل الصحيح التالي:</strong> {esc(ent['next'])}</div>"
                                )
                            payload[f"{q_key}_formatted"] = "\n\n".join(txt_parts)
                            payload[f"{q_key}_html"] = "".join(htm_parts)

                    for q_key, _ in Q5_TO_11:
                        payload[q_key] = text_answers[q_key].strip()

                    with st.spinner("جاري حفظ الجرد وإرسال الإيميل..."):
                        try:
                            res = call_apps_script(payload)
                            if res.get("success"):
                                st.session_state.submitted_success = True
                                st.session_state.submitted_relapsed = bool(res.get("relapsed", False))
                                st.session_state.submitted_message = res.get("message", "تم الإرسال بنجاح.")
                                st.rerun()
                            else:
                                if res.get("gate_status"):
                                    st.session_state.gate_status = res["gate_status"]
                                    rem = res["gate_status"].get("remaining_seconds")
                                    st.session_state.gate_deadline_ts = (
                                        time.time() + int(rem) if rem is not None else None
                                    )
                                st.error(res.get("message", "تعذر إرسال الجرد."))
                        except Exception as e:
                            st.error(f"حدث خطأ أثناء الإرسال: {e}")

    st.markdown(
        """
        <div class="wisdom-banner">
            "علينا توخي الحذر ألا ننجرف إلى القلق والندم أو التفكير الذي يسبب لنا المرض لأن ذلك قد يهلك نفعنا للآخرين.<br>
            بعد مراجعة يومنا نتوسل إلى الرب أن يغفر لنا وأن يهدينا إلى الإجراءات الإصلاحية التي يجب اتخاذها - م.م. صفحة 55"
        </div>
        """,
        unsafe_allow_html=True,
    )

# =========================================================
# تبويب 2: لوحة تحكم المدير
# =========================================================
with tab_admin:
    if not st.session_state.admin_logged_in:
        st.subheader("دخول المدير")
        admin_pwd = st.text_input("كلمة مرور المدير", type="password")
        if st.button("تسجيل الدخول", type="primary"):
            if admin_pwd == st.secrets.get("ADMIN_PASSWORD", ""):
                st.session_state.admin_logged_in = True
                st.rerun()
            else:
                st.error("كلمة المرور غير صحيحة.")
    else:
        col_a, col_b = st.columns([4, 1])
        with col_a:
            st.subheader("لوحة تحكم المدير")
        with col_b:
            if st.button("تسجيل خروج المدير", use_container_width=True):
                st.session_state.admin_logged_in = False
                st.rerun()

        with st.container(border=True):
            st.markdown("### ⏰ إعدادات وقت البوابة والفتح الاستثنائي")
            try:
                set_res = call_apps_script({"action": "admin_get_settings"})
                cur_set = set_res.get("settings", {}) if set_res.get("success") else {}
            except Exception as e:
                cur_set = {}
                st.error(f"تعذر جلب إعدادات الوقت: {e}")

            open_h, open_m, open_p = split_24h_to_12h(cur_set.get("open_time", "20:00"))
            close_h, close_m, close_p = split_24h_to_12h(cur_set.get("close_time", "00:30"))
            cur_mode = cur_set.get("override_mode", "auto")

            mode_labels = {
                "auto": "تلقائي حسب الوقت المحدد",
                "force_open": "فتح استثنائي فوري (تجاهل الوقت)",
                "force_closed": "إغلاق استثنائي فوري (تجاهل الوقت ووقف الإنهاء الآلي)",
            }
            mode_keys = list(mode_labels.keys())
            hours_list = list(range(1, 13))
            mins_list = list(range(0, 60))
            periods_list = ["مساءً", "صباحاً"]

            st.markdown("**وقت فتح البوابة (بالتوقيت المحلي لكل عضو):**")
            o1, o2, o3 = st.columns(3)
            with o1:
                sel_open_h = st.selectbox("الساعة", hours_list, index=hours_list.index(open_h), key="open_h")
            with o2:
                sel_open_m = st.selectbox("الدقيقة", mins_list, index=mins_list.index(open_m), format_func=lambda x: f"{x:02d}", key="open_m")
            with o3:
                sel_open_p = st.selectbox("الفترة", periods_list, index=periods_list.index(open_p), key="open_p")

            st.markdown("**وقت إغلاق البوابة (يدعم ما بعد منتصف الليل):**")
            c1_t, c2_t, c3_t = st.columns(3)
            with c1_t:
                sel_close_h = st.selectbox("الساعة", hours_list, index=hours_list.index(close_h), key="close_h")
            with c2_t:
                sel_close_m = st.selectbox("الدقيقة", mins_list, index=mins_list.index(close_m), format_func=lambda x: f"{x:02d}", key="close_m")
            with c3_t:
                sel_close_p = st.selectbox("الفترة", periods_list, index=periods_list.index(close_p), key="close_p")

            selected_mode = st.radio(
                "حالة البوابة",
                mode_keys,
                index=mode_keys.index(cur_mode) if cur_mode in mode_keys else 0,
                format_func=lambda k: mode_labels[k],
                horizontal=True,
            )

            if st.button("حفظ إعدادات البوابة", type="primary"):
                open_24 = combine_12h_to_24h(sel_open_h, sel_open_m, sel_open_p)
                close_24 = combine_12h_to_24h(sel_close_h, sel_close_m, sel_close_p)
                with st.spinner("جاري حفظ إعدادات البوابة ومزامنة المواعيد..."):
                    upd = call_apps_script(
                        {
                            "action": "admin_update_settings",
                            "open_time": open_24,
                            "close_time": close_24,
                            "override_mode": selected_mode,
                        }
                    )
                    if upd.get("success"):
                        st.session_state.login_gate_status = None
                        st.success(upd.get("message"))
                    else:
                        st.error(upd.get("message"))

        st.divider()

        st.markdown("### 👥 إدارة القائمة البيضاء وحالات التوجيه")
        wl_data = []
        try:
            res = call_apps_script({"action": "admin_get_whitelist"})
            if res.get("success"):
                wl_data = res.get("whitelist", [])
            else:
                st.error(res.get("message"))
        except Exception as e:
            st.error(f"تعذر تحميل القائمة: {e}")

        with st.container(border=True):
            st.markdown("**🔄 تغيير حالة عضو (قبول عذر / عودة بعد شهر رصانة / تجميد / إنهاء)**")
            if wl_data:
                member_options = {
                    f"{row['الاسم']} ({row['البريد الإلكتروني']}) — [{row['الحالة']}]": row["البريد الإلكتروني"]
                    for row in wl_data
                }
                selected_label = st.selectbox("اختر العضو", list(member_options.keys()), key="adm_status_member")
                target_email = member_options[selected_label]

                status_actions = {
                    "reactivate_excused": "✅ إعادة تفعيل بعذر مقبول (نشط — مع الاحتفاظ برصيد الجرود)",
                    "reactivate_sobriety": "🌱 إعادة تفعيل بعد إتمام شهر رصانة (نشط — تصفير العداد إلى 0)",
                    "freeze": "⏸️ تجميد مؤقت بعذر مسبق (مجمد بعذر — إيقاف المؤقت الآلي)",
                    "terminate": "⛔ إنهاء التوجيه يدوياً (توجيه منتهي)",
                    "relapse": "⚠️ تعليق التوجيه لانتكاسة (توجيه معلق — قفل 30 يوماً)",
                }
                chosen_action = st.selectbox(
                    "الإجراء المطلوب",
                    list(status_actions.keys()),
                    format_func=lambda k: status_actions[k],
                    key="adm_status_action",
                )

                c_opt1, c_opt2 = st.columns(2)
                with c_opt1:
                    send_email_flag = st.checkbox("إرسال إيميل إشعار للعضو (مع CC للمشرفين)", value=True)
                with c_opt2:
                    bypass_lock = False
                    if chosen_action == "reactivate_sobriety":
                        bypass_lock = st.checkbox("تجاوز شرط الـ 30 يوماً استثنائياً", value=False)

                if st.button("تطبيق تغيير الحالة", type="primary"):
                    with st.spinner("جاري تحديث حالة العضو..."):
                        st_res = call_apps_script(
                            {
                                "action": "admin_update_member_status",
                                "email": target_email,
                                "status_action": chosen_action,
                                "send_email": send_email_flag,
                                "bypass_sobriety_lock": bypass_lock,
                            }
                        )
                        if st_res.get("success"):
                            st.success(st_res.get("message"))
                            st.rerun()
                        else:
                            st.error(st_res.get("message"))
            else:
                st.info("لا يوجد أعضاء مسجلون حالياً في القائمة.")

        with st.container(border=True):
            st.markdown("**➕ إضافة عضو جديد أو تحديث اسمه**")
            c1, c2 = st.columns(2)
            with c1:
                new_email = st.text_input("البريد الإلكتروني", key="adm_new_email")
            with c2:
                new_name = st.text_input("الاسم", key="adm_new_name")
            if st.button("حفظ في القائمة البيضاء", type="primary"):
                if not new_email.strip() or not new_name.strip():
                    st.error("يرجى إدخال البريد الإلكتروني والاسم معاً.")
                else:
                    with st.spinner("جاري الحفظ..."):
                        res = call_apps_script(
                            {
                                "action": "admin_upsert_whitelist",
                                "email": new_email.strip().lower(),
                                "name": new_name.strip(),
                            }
                        )
                        if res.get("success"):
                            st.success(res.get("message"))
                            st.rerun()
                        else:
                            st.error(res.get("message"))

        with st.container(border=True):
            st.markdown("**🗑️ إزالة عضو نهائياً من القائمة البيضاء**")
            rem_email = st.text_input("البريد الإلكتروني المراد إزالته نهائياً", key="adm_rem_email")
            if st.button("إزالة نهائية من القائمة"):
                if not rem_email.strip():
                    st.error("يرجى إدخال البريد الإلكتروني.")
                else:
                    with st.spinner("جاري الإزالة..."):
                        res = call_apps_script(
                            {
                                "action": "admin_remove_whitelist",
                                "email": rem_email.strip().lower(),
                            }
                        )
                        if res.get("success"):
                            st.success(res.get("message"))
                            st.rerun()
                        else:
                            st.error(res.get("message"))

        st.markdown("**القائمة البيضاء وحالات التوجيه الحالية:**")
        if st.button("🔄 تحديث القائمة"):
            st.rerun()
        if wl_data:
            st.table(wl_data)
