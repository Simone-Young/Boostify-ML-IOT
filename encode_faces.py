import face_recognition
import os
import pickle
import cv2

print("🔄 Memulai proses encoding wajah...")

dataset_path = "dataset"
known_encodings = []
known_names = []

# Loop setiap folder (nama orang)
for nama in os.listdir(dataset_path):
    folder_path = os.path.join(dataset_path, nama)
    
    if not os.path.isdir(folder_path):
        continue
    
    print(f"\n👤 Memproses: {nama}")
    berhasil = 0
    gagal = 0

    # Loop setiap foto dalam folder
    for filename in os.listdir(folder_path):
        img_path = os.path.join(folder_path, filename)
        
        # Baca gambar
        image = cv2.imread(img_path)
        if image is None:
            continue
            
        # Convert BGR ke RGB
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Deteksi wajah & ambil encoding
        boxes = face_recognition.face_locations(rgb)
        encodings = face_recognition.face_encodings(rgb, boxes)
        
        if len(encodings) > 0:
            known_encodings.append(encodings[0])
            known_names.append(nama)
            berhasil += 1
        else:
            gagal += 1

    print(f"   ✅ Berhasil: {berhasil} foto")
    print(f"   ❌ Gagal (wajah tidak terdeteksi): {gagal} foto")

# Simpan hasil encoding ke file
print("\n💾 Menyimpan encodings...")
data = {"encodings": known_encodings, "names": known_names}
with open("encodings.pkl", "wb") as f:
    pickle.dump(data, f)

print(f"✅ Selesai! Total encoding tersimpan: {len(known_encodings)}")