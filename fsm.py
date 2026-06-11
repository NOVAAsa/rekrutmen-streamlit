from enum import Enum, auto
from engine import CareerEngine

class State(Enum):
    IDLE = auto()             # q0
    WAITING_SKILLS = auto()   # q1
    WAITING_INTEREST = auto() # q_new (MINAT BIDANG)
    WAITING_FILTERS = auto()  # q2
    COMPLETED = auto()        # qf

class CareerFSM:
    def __init__(self):
        self.state = State.IDLE
        self.nlp = CareerEngine()
        self.rekomendasi_awal = []
        self.bidang_pilihan = ""  # Menyimpan minat bidang dari user
        self.response = ""

    def step(self, user_input=""):
        user_input = user_input.strip()
        intent = self.nlp.detect_intent(user_input)

        # GLOBAL RESET SYSTEM
        if intent == "RESET":
            self.state = State.IDLE
            self.rekomendasi_awal = []
            self.bidang_pilihan = ""
            self.response = "Sistem di-reset total. Ada yang bisa saya bantu? 👋"
            return

        # LOGIKA PERPINDAHAN STATE (DFA)
        if self.state == State.IDLE:
            if intent == "MINTA_REKOMENDASI":
                self.state = State.WAITING_SKILLS
                self.response = "Tentu! Silakan masukkan skill Anda pada formulir di atas."
            else:
                self.response = "Halo! Silakan ketik *'rekomendasi pekerjaan'* atau *'cari kerja'* untuk mulai."

        # Catatan: Perpindahan q1, q_new, dan q2 dikendalikan langsung oleh Form di app.py 
        # agar transisi data komponen Streamlit berjalan sinkron.