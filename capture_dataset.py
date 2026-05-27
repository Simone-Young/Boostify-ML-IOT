import cv2
import os
import time

nama = input("Masukkan nama orang: ")
jumlah_foto = 100
delay = 0.3  # jeda antar foto (detik)

save_path = f"dataset/{nama}"
os.makedirs(save_path, exist_ok=True)

cap = cv2.VideoCapture(0)
count = 0

print(f"Bersiap mengambil {jumlah_foto} foto untuk '{nama}'...")
print("Tekan ENTER untuk mulai, Q untuk berhenti")

# Tunggu user tekan ENTER
input()

while count < jumlah_foto:
    ret, frame = cap.read()
    if not ret:
        break

    # Simpan foto
    img_path = f"{save_path}/img{count:03d}.jpg"
    cv2.imwrite(img_path, frame)
    count += 1
    print(f"📸 Foto {count}/{jumlah_foto} disimpan")

    # Tampilkan preview
    cv2.putText(frame, f"Foto: {count}/{jumlah_foto}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.putText(frame, f"Nama: {nama}", (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
    cv2.imshow("Auto Capture - Q untuk berhenti", frame)

    # Delay antar foto
    time.sleep(delay)

    # Tekan Q untuk berhenti paksa
    if cv2.waitKey(1) == ord('q'):
        print("Dihentikan manual.")
        break

cap.release()
cv2.destroyAllWindows()
print(f"✅ Selesai! {count} foto tersimpan di folder '{save_path}'")