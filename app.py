import streamlit as st
from fsm import CareerFSM, State

st.set_page_config(
    page_title="Advanced IT Career Chatbot",
    layout="wide"
)

if "bot" not in st.session_state:
    st.session_state.bot = CareerFSM()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {
            "role": "assistant",
            "content": "Halo! Saya CareerBot. Saya bisa membantu memberikan rekomendasi karier IT berdasarkan skill, minat, perusahaan, dan daerah."
        }
    ]


def generate_dfa_dot(current_state):
    states = {
        State.IDLE: "q0\nIDLE",
        State.WAITING_SKILLS: "q1\nSKILL",
        State.WAITING_INTEREST: "q2\nMINAT",
        State.WAITING_FILTERS: "q3\nFILTER",
        State.COMPLETED: "qf\nDONE",
    }

    def color(state):
        return "#00D2FF" if current_state == state else "#1E293B"

    def font(state):
        return "black" if current_state == state else "white"

    return f"""
    digraph G {{
        rankdir=LR;
        background="transparent";

        node [shape=circle, style=filled, fontname="Arial", fontsize=10, penwidth=2];
        edge [fontname="Arial", fontsize=9, color="#94a3b8", fontcolor="#94a3b8"];

        start [label="", shape=point];

        q0 [label="{states[State.IDLE]}", fillcolor="{color(State.IDLE)}", fontcolor="{font(State.IDLE)}", color="#00D2FF"];
        q1 [label="{states[State.WAITING_SKILLS]}", fillcolor="{color(State.WAITING_SKILLS)}", fontcolor="{font(State.WAITING_SKILLS)}", color="#00D2FF"];
        q2 [label="{states[State.WAITING_INTEREST]}", fillcolor="{color(State.WAITING_INTEREST)}", fontcolor="{font(State.WAITING_INTEREST)}", color="#00D2FF"];
        q3 [label="{states[State.WAITING_FILTERS]}", fillcolor="{color(State.WAITING_FILTERS)}", fontcolor="{font(State.WAITING_FILTERS)}", color="#00D2FF"];
        qf [label="{states[State.COMPLETED]}", shape=doublecircle, fillcolor="{color(State.COMPLETED)}", fontcolor="{font(State.COMPLETED)}", color="#00D2FF"];

        start -> q0;
        q0 -> q1 [label="mulai"];
        q1 -> q2 [label="input skill"];
        q2 -> q3 [label="pilih minat"];
        q3 -> qf [label="filter"];
        qf -> q0 [label="reset"];
    }}
    """


with st.sidebar:
    st.header("🔧 DFA Live State Tracker")
    st.graphviz_chart(generate_dfa_dot(st.session_state.bot.state))
    st.info(f"Current State: `{st.session_state.bot.state.name}`")

    st.write("---")
    st.subheader("Keterangan State")
    st.write("""
    - q0: Awal
    - q1: Input Skill
    - q2: Pilih Minat
    - q3: Filter Rekrutmen
    - qf: Hasil Akhir
    """)

st.title("💼 Advanced IT Career Chatbot")
st.caption("Sistem Rekomendasi Karier IT Berbasis FSM / DFA dan Rule-Based Scoring")
st.write("---")

for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.write(message["content"])


if st.session_state.bot.state == State.WAITING_SKILLS:
    semua_skill = set()

    for pekerjaan, data in st.session_state.bot.nlp.dataset_pekerjaan.items():
        if isinstance(data, dict):
            semua_skill.update(data.get("skills", []))
        elif isinstance(data, list):
            semua_skill.update(data)

    pilihan_skill = sorted(list(semua_skill))

    if "Skill Lainnya" not in pilihan_skill:
        pilihan_skill.append("Skill Lainnya")

    with st.form("skill_form"):
        st.subheader("1. Input Skill")
        st.write("Pilih skill yang Anda kuasai.")

        skill_terpilih = st.multiselect("Skill:", pilihan_skill)

        input_manual = ""
        if "Skill Lainnya" in skill_terpilih:
            input_manual = st.text_input("Masukkan skill tambahan, pisahkan dengan koma:")

        submit = st.form_submit_button("Lanjut ke Minat Bidang")

        if submit:
            list_input = [s for s in skill_terpilih if s != "Skill Lainnya"]

            if input_manual:
                tambahan = [s.strip() for s in input_manual.replace(",", " ").split() if s.strip()]
                list_input.extend(tambahan)

            if not list_input:
                st.warning("Minimal pilih satu skill.")
            else:
                input_skill = " ".join(list_input)
                rekomendasi = st.session_state.bot.nlp.hitung_rekomendasi_awal(input_skill)

                st.session_state.chat_history.append({
                    "role": "user",
                    "content": f"Skill saya: {', '.join(list_input)}"
                })

                if rekomendasi:
                    st.session_state.bot.rekomendasi_awal = rekomendasi
                    st.session_state.bot.state = State.WAITING_INTEREST
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": "Skill diterima. Sekarang pilih minat bidang utama Anda."
                    })
                    st.rerun()
                else:
                    st.error("Skill belum cocok dengan dataset pekerjaan.")


elif st.session_state.bot.state == State.WAITING_INTEREST:
    with st.form("interest_form"):
        st.subheader("2. Minat Bidang")

        bidang = st.radio(
            "Pilih bidang yang paling Anda minati:",
            [
                "Web",
                "Mobile",
                "Data & AI",
                "Design",
                "DevOps & Security"
            ]
        )

        submit = st.form_submit_button("Lanjut ke Filter Rekrutmen")

        if submit:
            st.session_state.bot.bidang_pilihan = bidang
            st.session_state.bot.state = State.WAITING_FILTERS

            st.session_state.chat_history.append({
                "role": "user",
                "content": f"Minat bidang saya: {bidang}"
            })

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": "Minat bidang disimpan. Sekarang pilih kriteria perusahaan dan daerah."
            })

            st.rerun()


elif st.session_state.bot.state == State.WAITING_FILTERS:
    with st.form("filter_form"):
        st.subheader("3. Filter Rekrutmen")

        perusahaan = st.selectbox(
            "Jenis Perusahaan:",
            ["Startup / Tech Company", "Corporate / Bank", "Software House"]
        )

        daerah = st.selectbox(
            "Daerah Kerja:",
            ["Jakarta", "Bandung", "Surabaya", "Yogyakarta", "Remote"]
        )

        tipe_kerja = st.selectbox(
            "Tipe Kerja:",
            ["WFO", "Hybrid", "Remote"]
        )

        gaji = st.selectbox(
            "Gaji yang Diharapkan:",
            ["3-5 juta", "5-8 juta", "8-12 juta", ">12 juta"]
        )

        submit = st.form_submit_button("Cari Rekomendasi Karier")

        if submit:
            hasil = []

            for item in st.session_state.bot.rekomendasi_awal:
                pekerjaan = item.get("pekerjaan", item.get("nama", "Pekerjaan IT"))
                skor = item.get("persentase", item.get("skor", 0))
                skill_cocok = item.get("skill_cocok", item.get("skills_cocok", []))
                alasan = item.get("alasan", [])

                if not isinstance(skill_cocok, list):
                    skill_cocok = [str(skill_cocok)]

                if not isinstance(alasan, list):
                    alasan = [str(alasan)]

                try:
                    skor = float(skor)
                except Exception:
                    skor = 0

                pekerjaan_lower = pekerjaan.lower()
                bidang_lower = st.session_state.bot.bidang_pilihan.lower()

                if bidang_lower == "web" and any(k in pekerjaan_lower for k in ["web", "frontend", "backend", "fullstack", "full stack"]):
                    skor += 10
                    alasan.append("Sesuai dengan minat bidang Web")

                elif bidang_lower == "mobile" and any(k in pekerjaan_lower for k in ["mobile", "android", "ios", "flutter"]):
                    skor += 10
                    alasan.append("Sesuai dengan minat bidang Mobile")

                elif bidang_lower == "data & ai" and any(k in pekerjaan_lower for k in ["data", "ai", "machine learning", "analyst"]):
                    skor += 10
                    alasan.append("Sesuai dengan minat bidang Data & AI")

                elif bidang_lower == "design" and any(k in pekerjaan_lower for k in ["design", "ui", "ux"]):
                    skor += 10
                    alasan.append("Sesuai dengan minat bidang Design")

                elif bidang_lower == "devops & security" and any(k in pekerjaan_lower for k in ["devops", "security", "cyber", "cloud"]):
                    skor += 10
                    alasan.append("Sesuai dengan minat bidang DevOps & Security")

                if daerah == "Remote" or tipe_kerja == "Remote":
                    skor += 5
                    alasan.append("Mendukung pilihan kerja remote")

                if perusahaan == "Startup / Tech Company":
                    skor += 5
                    alasan.append("Cocok untuk lingkungan startup atau perusahaan teknologi")
                elif perusahaan == "Corporate / Bank":
                    skor += 5
                    alasan.append("Cocok untuk perusahaan korporat atau perbankan")
                elif perusahaan == "Software House":
                    skor += 5
                    alasan.append("Cocok untuk lingkungan software house")

                hasil.append({
                    "pekerjaan": pekerjaan,
                    "persentase": min(skor, 100),
                    "skill_cocok": skill_cocok,
                    "alasan": alasan
                })

            hasil = sorted(hasil, key=lambda x: x["persentase"], reverse=True)

            st.session_state.chat_history.append({
                "role": "user",
                "content": f"Perusahaan: {perusahaan}, Daerah: {daerah}, Tipe Kerja: {tipe_kerja}, Gaji: {gaji}"
            })

            if hasil:
                response = "Berikut hasil rekomendasi karier IT berdasarkan profil Anda:\n\n"
                response += f"**Perusahaan:** {perusahaan}\n\n"
                response += f"**Daerah:** {daerah}\n\n"
                response += f"**Tipe Kerja:** {tipe_kerja}\n\n"
                response += f"**Gaji Harapan:** {gaji}\n\n"
                response += "---\n\n"

                for i, item in enumerate(hasil[:5], start=1):
                    icon = "🌟" if i == 1 else "•"
                    response += f"{icon} **{item['pekerjaan']}** — Kesesuaian: **{item['persentase']:.1f}%**\n\n"
                    response += f"Skill cocok: {', '.join(item['skill_cocok'])}\n\n"
                    response += f"Alasan: {', '.join(item['alasan'])}\n\n"

                response += "---\n\n"
                response += f"🎯 **Rekomendasi Final:** {hasil[0]['pekerjaan']} ({hasil[0]['persentase']:.1f}% cocok)\n\n"

                if hasil[0]["persentase"] < 50:
                    response += "Catatan: Skor masih rendah. Sebaiknya tambahkan skill atau pilih bidang yang lebih sesuai.\n\n"

                response += "Ketik **reset** untuk mencoba ulang."
            else:
                response = "Maaf, belum ada rekomendasi yang cocok. Ketik reset untuk mencoba ulang."

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": response
            })

            st.session_state.bot.state = State.COMPLETED
            st.rerun()


else:
    if user_input := st.chat_input("Ketik pesan Anda di sini..."):
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_input
        })

        st.session_state.bot.step(user_input)
        bot_response = st.session_state.bot.response

        if "reset" in user_input.lower():
            st.session_state.chat_history = [
                {
                    "role": "assistant",
                    "content": bot_response
                }
            ]
        else:
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": bot_response
            })

        st.rerun()