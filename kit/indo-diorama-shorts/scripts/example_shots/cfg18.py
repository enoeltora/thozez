TOTAL = 23.4
CARDS = '''CARDS = [
 dict(t0=7.4, t1=9.9, label="Dekat pantai", big=lambda u: "30–50 km/jam", delta="melambat", td=8.6, foot="NOAA"),
 dict(t0=13.4, t1=16.0, label="Aceh, 26 Des 2004", big=lambda u: f"{int(51 * u)} m", foot="tinggi maksimum · NTHMP/NWS"),
]'''
TAGS = '''TAGS = [("jet", "Pesawat jet", -0.5, 3.0, False), ("wave", "Tsunami", -0.5, 3.0, True), ("ruler", "±1 m", 3.3, 6.9, True),
        ("wave", "Gelombang meninggi", 10.6, 12.2, True), ("beach", "Pantai", 10.3, 12.2, False), ("house", "Rumah 2 lantai", 13.0, 16.0, False),
        ("fish", "Dasar laut terlihat", 17.4, 18.4, True), ("hill", "Tempat tinggi", 18.6, 20.0, True)]'''
CLAIM = 'CLAIM = [["TSUNAMI"], [("800 KM/JAM",)]]; CLAIM_SUB = "secepat pesawat jet · NOAA"; CLAIM_T = (0.0, 2.75); CLAIM_BACK = TOTAL - 0.45; CLAIM_SIZE = 110; CLAIM_Y = 372'
FOLLOW_T = (21.85, 23.0)
CREDIT = "Ilustrasi (tinggi dilebihkan) · data: NOAA, NWS/NTHMP"
SHARE = 'SHARE = "Kirim ke temanmu yang suka ke pantai"; SHARE_T = (19.3, 21.6)'
STEPS = 'STEPS = [(1, 3, "Laut dalam: cepat, rendah", 3.3, 7.2), (2, 3, "Dekat pantai: lambat, tinggi", 7.3, 12.2), (3, 3, "Air surut? Lari ke atas", 16.4, 20.0)]'
BADGE = "FAKTA #18  ×  TSUNAMI"
GRAD = "flow"
