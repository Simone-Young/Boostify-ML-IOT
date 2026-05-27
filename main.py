import face_recognition
import cv2
import pickle
import numpy as np
import requests
from datetime import datetime, date
import time
import os
import pygame
import random

# ── Konfigurasi ──────────────────────────────────────
SUPABASE_URL = "https://pemkjqfzleoouwhuvaob.supabase.co"
SUPABASE_KEY = "sb_publishable_CVBCV2uf9MQQnUi..."
HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json"
}
COOLDOWN = 10

# ── Kata-kata penyemangat ─────────────────────────────
MOTIVASI = [
    "Semangat kerja hari ini! 💪",
    "Kamu luar biasa! Tetap semangat!",
    "Hari baru, semangat baru!",
    "Kerja keras hari ini, hasil luar biasa!",
    "Kamu bisa! Selamat bekerja!",
    "Senyum dan semangat sepanjang hari!",
    "Produktif hari ini ya! 🚀",
    "Tetap fokus, kamu pasti bisa!",
    "Selamat datang, semoga harimu menyenangkan!",
    "Mulai hari dengan penuh semangat!",
]

# ── Setup LCD (pygame) ────────────────────────────────
pygame.init()

# Untuk LCD TFT 3.5" resolusinya 480x320
# Kalau pakai HDMI biasa ganti jadi (1280, 720)
LCD_W, LCD_H = 480, 320

# Uncomment baris ini kalau jalan di Raspi (fullscreen ke LCD)
# os.putenv('SDL_FBDEV', '/dev/fb1')
# os.putenv('SDL_VIDEODRIVER', 'fbcon')

screen = pygame.display.set_mode((LCD_W, LCD_H))
pygame.display.set_caption("Boostify Attendance")

# Font
font_besar  = pygame.font.SysFont("dejavusans", 36, bold=True)
font_sedang = pygame.font.SysFont("dejavusans", 24)
font_kecil  = pygame.font.SysFont("dejavusans", 18)

# Warna
HITAM  = (0, 0, 0)
PUTIH  = (255, 255, 255)
HIJAU  = (0, 200, 100)
MERAH  = (220, 50, 50)
BIRU   = (30, 144, 255)
KUNING = (255, 215, 0)
ABU    = (40, 40, 40)

# ── Fungsi tampilan LCD ───────────────────────────────
def tampil_standby():
    screen.fill(ABU)
    jam = datetime.now().strftime("%H:%M:%S")
    tgl = datetime.now().strftime("%A, %d %B %Y")

    # Judul
    judul = font_besar.render("BOOSTIFY", True, KUNING)
    screen.blit(judul, (LCD_W//2 - judul.get_width()//2, 30))

    # Garis
    pygame.draw.line(screen, KUNING, (40, 85), (LCD_W-40, 85), 2)

    # Jam
    teks_jam = font_besar.render(jam, True, PUTIH)
    screen.blit(teks_jam, (LCD_W//2 - teks_jam.get_width()//2, 110))

    # Tanggal
    teks_tgl = font_kecil.render(tgl, True, ABU)
    screen.blit(teks_tgl, (LCD_W//2 - teks_tgl.get_width()//2, 175))

    # Instruksi
    instruksi = font_sedang.render("Hadapkan wajah ke kamera", True, (150, 150, 150))
    screen.blit(instruksi, (LCD_W//2 - instruksi.get_width()//2, 230))

    pygame.display.flip()

def tampil_dikenali(name, motivasi):
    screen.fill(ABU)

    # Header hijau
    pygame.draw.rect(screen, HIJAU, (0, 0, LCD_W, 80))
    teks_ok = font_besar.render("✓ ABSENSI BERHASIL", True, HITAM)
    screen.blit(teks_ok, (LCD_W//2 - teks_ok.get_width()//2, 22))

    # Nama
    teks_nama = font_besar.render(name.upper(), True, KUNING)
    screen.blit(teks_nama, (LCD_W//2 - teks_nama.get_width()//2, 110))

    # Jam absen
    jam = datetime.now().strftime("%H:%M:%S")
    teks_jam = font_sedang.render(f"Pukul {jam}", True, PUTIH)
    screen.blit(teks_jam, (LCD_W//2 - teks_jam.get_width()//2, 165))

    # Garis pemisah
    pygame.draw.line(screen, (80, 80, 80), (40, 200), (LCD_W-40, 200), 1)

    # Kata penyemangat (wrap otomatis)
    kata = font_sedang.render(motivasi, True, BIRU)
    if kata.get_width() > LCD_W - 40:
        # Potong jadi 2 baris kalau terlalu panjang
        kata = font_kecil.render(motivasi, True, BIRU)
    screen.blit(kata, (LCD_W//2 - kata.get_width()//2, 220))

    pygame.display.flip()

def tampil_sudah_absen(name):
    screen.fill(ABU)

    # Header kuning
    pygame.draw.rect(screen, KUNING, (0, 0, LCD_W, 80))
    teks = font_sedang.render("⚠ SUDAH ABSEN HARI INI", True, HITAM)
    screen.blit(teks, (LCD_W//2 - teks.get_width()//2, 25))

    teks_nama = font_besar.render(name.upper(), True, PUTIH)
    screen.blit(teks_nama, (LCD_W//2 - teks_nama.get_width()//2, 110))

    pesan = font_sedang.render("Tetap semangat ya! 😊", True, (150, 200, 255))
    screen.blit(pesan, (LCD_W//2 - pesan.get_width()//2, 200))

    pygame.display.flip()

def tampil_unknown():
    screen.fill(ABU)
    pygame.draw.rect(screen, MERAH, (0, 0, LCD_W, 80))
    teks = font_besar.render("WAJAH TIDAK DIKENAL", True, PUTIH)
    screen.blit(teks, (LCD_W//2 - teks.get_width()//2, 22))

    pesan = font_sedang.render("Silakan daftar terlebih dahulu", True, (200, 200, 200))
    screen.blit(pesan, (LCD_W//2 - pesan.get_width()//2, 150))

    pygame.display.flip()

# ── Fungsi Supabase ───────────────────────────────────
def sudah_absen_hari_ini(name):
    today = date.today().isoformat()
    url = f"{SUPABASE_URL}/rest/v1/attendances"
    params = {
        "select": "id",
        "name": f"eq.{name}",
        "timestamp": f"gte.{today}T00:00:00"
    }
    res = requests.get(url, headers=HEADERS, params=params)
    return len(res.json()) > 0

def kirim_absensi(name, assistant_code):
    url = f"{SUPABASE_URL}/rest/v1/attendances"
    payload = {
        "name": name,
        "assistant_code": assistant_code,
        "timestamp": datetime.now().isoformat()
    }
    res = requests.post(url, headers=HEADERS, json=payload)
    if res.status_code == 201:
        print(f"✅ Absensi {name} berhasil!")
    else:
        print(f"❌ Gagal: {res.text}")

def get_assistant_code(name):
    url = f"{SUPABASE_URL}/rest/v1/users"
    params = {"select": "assistant_code", "name": f"eq.{name}"}
    res = requests.get(url, headers=HEADERS, params=params)
    data = res.json()
    return data[0]["assistant_code"] if data else "UNK"

def play_suara(name):
    os.system(f'espeak "Welcome {name}, attendance recorded." &')

# ── Load encodings ────────────────────────────────────
print("🔄 Loading encodings...")
with open("encodings.pkl", "rb") as f:
    data = pickle.load(f)
known_encodings = data["encodings"]
known_names     = data["names"]
print(f"✅ {len(known_encodings)} encoding loaded!")

# ── Main Loop ─────────────────────────────────────────
cap = cv2.VideoCapture(0)
last_recognized   = {}
process_this_frame = True

# Waktu tampil pesan (detik)
DURASI_PESAN = 4
waktu_pesan   = 0
mode_tampilan = "standby"

print("🎥 Sistem aktif! Tekan Q untuk berhenti.")

while True:
    # Handle pygame events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            cap.release()
            pygame.quit()
            exit()

    ret, frame = cap.read()
    if not ret:
        break

    now = time.time()

    # Kembali ke standby setelah durasi pesan habis
    if mode_tampilan != "standby" and now - waktu_pesan > DURASI_PESAN:
        mode_tampilan = "standby"

    if process_this_frame:
        small = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb   = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb, model="hog")
        face_encodings = face_recognition.face_encodings(rgb, face_locations)

        for (top, right, bottom, left), enc in zip(face_locations, face_encodings):
            matches = face_recognition.compare_faces(known_encodings, enc, tolerance=0.5)
            name    = "Unknown"

            if True in matches:
                distances  = face_recognition.face_distance(known_encodings, enc)
                best_match = np.argmin(distances)
                if matches[best_match]:
                    name = known_names[best_match]

            if name != "Unknown":
                last_time = last_recognized.get(name, 0)
                if now - last_time > COOLDOWN:
                    if not sudah_absen_hari_ini(name):
                        motivasi = random.choice(MOTIVASI)
                        assistant_code = get_assistant_code(name)
                        kirim_absensi(name, assistant_code)
                        play_suara(name)
                        tampil_dikenali(name, motivasi)
                        mode_tampilan = "dikenali"
                        waktu_pesan   = now
                    else:
                        tampil_sudah_absen(name)
                        mode_tampilan = "sudah_absen"
                        waktu_pesan   = now
                    last_recognized[name] = now
            else:
                if mode_tampilan == "standby":
                    tampil_unknown()
                    waktu_pesan   = now
                    mode_tampilan = "unknown"

            # Gambar kotak di preview OpenCV
            top *= 4; right *= 4; bottom *= 4; left *= 4
            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            cv2.rectangle(frame, (left, bottom-35), (right, bottom), color, cv2.FILLED)
            cv2.putText(frame, name, (left+6, bottom-6),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    process_this_frame = not process_this_frame

    # Update standby kalau tidak ada wajah
    if mode_tampilan == "standby":
        tampil_standby()

    cv2.imshow("Boostify - Preview", frame)
    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
pygame.quit()
cv2.destroyAllWindows()