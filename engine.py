import re

class CareerEngine:
    def __init__(self):
        # 1. DATASET UTAMA PEKERJAAN IT (Lebih Spesifik & Bervariasi)
        self.dataset_pekerjaan = {
            "Mobile Developer (Android/iOS)": ["flutter", "kotlin", "swift", "dart", "android", "ios"],
            "Backend Engineer": ["python", "sql", "node.js", "express", "golang", "api", "graphql"],
            "Frontend Engineer": ["html", "css", "javascript", "react", "vue", "tailwind", "next.js"],
            "Fullstack Developer": ["html", "css", "javascript", "react", "node.js", "sql", "api"],
            "Data Analyst": ["python", "sql", "tableau", "excel", "statistics", "power bi"],
            "Data Scientist": ["python", "sql", "machine learning", "statistics", "r", "pandas"],
            "AI / Machine Learning Engineer": ["python", "machine learning", "deep learning", "pytorch", "tensorflow", "nlp"],
            "UI/UX Designer": ["figma", "adobe xd", "wireframing", "prototyping", "ux", "research"],
            "DevOps Engineer": ["docker", "kubernetes", "aws", "ci/cd", "linux", "nginx"],
            "Cybersecurity Specialist": ["linux", "networking", "penetration testing", "wireshark", "security", "firewall"]
        }

        # 2. KAMUS SINONIM (Lexical Mapping)
        self.sinonim = {
            "js": "javascript",
            "reactjs": "react",
            "vuejs": "vue",
            "nextjs": "next.js",
            "py": "python",
            "postgres": "sql",
            "mysql": "sql",
            "database": "sql",
            "desain": "ux",
            "design": "ux",
            "wireframe": "wireframing",
            "ai": "machine learning",
            "ml": "machine learning",
            "statistika": "statistics",
            "powerbi": "power bi",
            "pentest": "penetration testing",
            "jaringan": "networking",
            "cicd": "ci/cd"
        }

        # 3. DATA PERUSAHAAN DAN DAERAH (Kombinasi Filter Rekrutmen)
        self.meta_data = {
            "Mobile Developer (Android/iOS)": {
                "perusahaan": ["Startup / Tech Company", "Corporate / Bank"],
                "daerah": ["Jakarta", "Bandung", "Remote"]
            },
            "Backend Engineer": {
                "perusahaan": ["Corporate / Bank", "Software House", "Startup / Tech Company"],
                "daerah": ["Jakarta", "Surabaya", "Yogyakarta", "Remote"]
            },
            "Frontend Engineer": {
                "perusahaan": ["Software House", "Startup / Tech Company"],
                "daerah": ["Jakarta", "Bandung", "Yogyakarta", "Remote"]
            },
            "Fullstack Developer": {
                "perusahaan": ["Startup / Tech Company", "Software House"],
                "daerah": ["Jakarta", "Bandung", "Surabaya", "Remote"]
            },
            "Data Analyst": {
                "perusahaan": ["Corporate / Bank", "Startup / Tech Company"],
                "daerah": ["Jakarta", "Surabaya", "Remote"]
            },
            "Data Scientist": {
                "perusahaan": ["Corporate / Bank", "Startup / Tech Company"],
                "daerah": ["Jakarta", "Remote"]
            },
            "AI / Machine Learning Engineer": {
                "perusahaan": ["Startup / Tech Company"],
                "daerah": ["Jakarta", "Bandung", "Remote"]
            },
            "UI/UX Designer": {
                "perusahaan": ["Software House", "Startup / Tech Company"],
                "daerah": ["Jakarta", "Bandung", "Remote"]
            },
            "DevOps Engineer": {
                "perusahaan": ["Corporate / Bank", "Startup / Tech Company"],
                "daerah": ["Jakarta", "Surabaya", "Remote"]
            },
            "Cybersecurity Specialist": {
                "perusahaan": ["Corporate / Bank"],
                "daerah": ["Jakarta", "Yogyakarta"]
            }
        }

    def detect_intent(self, text):
        text = text.lower()
        if re.search(r"\b(rekomendasi|kerja|karir|cari kerja|mulai|menemukan pekerjaan|pekerjaan)\b", text):
            return "MINTA_REKOMENDASI"
        if re.search(r"\b(reset|ulang|mulai lagi|bersihkan)\b", text):
            return "RESET"
        return "UNKNOWN"

    def hitung_rekomendasi_awal(self, user_input_text):
        text_clean = user_input_text.lower().replace(",", " ").replace(".", " ")
        raw_tokens = [word.strip() for word in text_clean.split() if word.strip()]
        
        processed_tokens = []
        for token in raw_tokens:
            if token in self.sinonim:
                processed_tokens.append(self.sinonim[token])
            else:
                processed_tokens.append(token)
                
        user_skill_set = set(processed_tokens)
        hasil_rekomendasi = []
        
        for pekerjaan, skill_wajib in self.dataset_pekerjaan.items():
            skill_cocok = user_skill_set.intersection(set(skill_wajib))
            jumlah_cocok = len(skill_cocok)
            
            if jumlah_cocok > 0:
                persentase = (jumlah_cocok / len(skill_wajib)) * 100
                hasil_rekomendasi.append({
                    "pekerjaan": pekerjaan,
                    "persentase": persentase,
                    "skill_cocok": list(skill_cocok)
                })
        
        if hasil_rekomendasi:
            hasil_rekomendasi = sorted(hasil_rekomendasi, key=lambda x: x['persentase'], reverse=True)
            
        return hasil_rekomendasi

    def saring_dengan_filter(self, list_rekomendasi, perusahaan_pilihan, daerah_pilihan):
        hasil_akhir = []
        for item in list_rekomendasi:
            pekerjaan = item["pekerjaan"]
            if pekerjaan in self.meta_data:
                meta = self.meta_data[pekerjaan]
                if perusahaan_pilihan in meta["perusahaan"] and daerah_pilihan in meta["daerah"]:
                    hasil_akhir.append(item)
        return hasil_akhir