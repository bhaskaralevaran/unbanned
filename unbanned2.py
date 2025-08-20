import json
import os
import datetime
import hashlib
import sys

# --- Konfigurasi dan data bisnis ---
# Harga untuk setiap jenis kasus
CASES = {
    '1': {'name': 'Spam', 'price': 5000},
    '2': {'name': 'Perma Tinjau', 'price': 10000},
    '3': {'name': 'Perma Hard Fresh', 'price': 12000},
    '4': {'name': 'Perma Hard Lumut', 'price': 20000},
}

# Detail pembayaran dan seller
PAYMENT_DETAILS = {
    'DANA': '0812-3456-7890',
    'OVO': '0812-3456-7890',
    'Gopay': '0812-3456-7890',
}
SELLER_WA_NUMBER = '6283895957554'

# Nama file untuk menyimpan data
SUBMISSIONS_FILE = 'submissions.json'
# Nama file untuk menyimpan hash PIN admin
ADMIN_PIN_FILE = '.admin_pin_hash'

def clear_screen():
    """Membersihkan layar terminal."""
    os.system('cls' if os.name == 'nt' else 'clear')

def load_submissions():
    """Memuat data pengajuan dari file JSON."""
    if os.path.exists(SUBMISSIONS_FILE) and os.path.getsize(SUBMISSIONS_FILE) > 0:
        with open(SUBMISSIONS_FILE, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []

def save_submissions(data):
    """Menyimpan data pengajuan ke file JSON."""
    with open(SUBMISSIONS_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def hash_pin(pin):
    """Membuat hash dari PIN menggunakan SHA256."""
    return hashlib.sha256(pin.encode('utf-8')).hexdigest()

def save_pin_hash(pin):
    """Menyimpan hash PIN ke file tersembunyi."""
    hashed_pin = hash_pin(pin)
    with open(ADMIN_PIN_FILE, 'w') as f:
        f.write(hashed_pin)
    print(f"PIN admin berhasil diatur dan disimpan di file '{ADMIN_PIN_FILE}'.")
    print("File ini tersembunyi di sistem Linux/Termux.")

def load_pin_hash():
    """Memuat hash PIN dari file tersembunyi."""
    if os.path.exists(ADMIN_PIN_FILE):
        with open(ADMIN_PIN_FILE, 'r') as f:
            return f.read().strip()
    return None

def setup_pin_mode():
    """Mode untuk mengatur PIN admin pertama kali."""
    clear_screen()
    show_header("Pengaturan PIN Admin")
    print("Mode ini hanya perlu dijalankan SATU KALI untuk mengatur PIN Anda.")
    pin1 = input("Masukkan PIN baru: ")
    pin2 = input("Ulangi PIN: ")

    if pin1 == pin2:
        save_pin_hash(pin1)
        print("\nPIN berhasil diatur. Anda sekarang bisa menjalankan skrip seperti biasa.")
    else:
        print("\n[!] PIN tidak cocok. Silakan coba lagi.")
    sys.exit() # Keluar setelah setup

def show_header(title):
    """Menampilkan header dengan gaya cyber."""
    print("=" * 40)
    print(f"| {' ':<3}>> {title} <<{' ':<3} |")
    print("=" * 40)
    print()

def user_submit_form():
    """Menjalankan alur pengajuan untuk pengguna."""
    clear_screen()
    show_header("Form Pengajuan Unbanned WA")

    # Input nomor WhatsApp
    phone_number = input("Masukkan Nomor WhatsApp (misal: 6281234567890): ")
    if not phone_number.isdigit() or not phone_number.startswith('62') or len(phone_number) < 10:
        print("\n[!] Format nomor tidak valid. Gunakan format '62...'.")
        input("Tekan Enter untuk kembali ke menu...")
        return

    # Pilih jenis kasus
    print("\nPilih Jenis Kasus:")
    for key, case in CASES.items():
        print(f"[{key}] {case['name']} (Rp {case['price']:,})")
    
    choice = input("Pilihan Anda (angka): ")
    selected_case = CASES.get(choice)
    if not selected_case:
        print("\n[!] Pilihan tidak valid.")
        input("Tekan Enter untuk kembali ke menu...")
        return

    # Tampilkan detail pembayaran
    print("\n--- Halaman Pembayaran ---")
    print(f"Jenis Kasus: {selected_case['name']}")
    print(f"Biaya: Rp {selected_case['price']:,}")
    print("\nSilakan lakukan pembayaran ke salah satu nomor berikut:")
    for method, number in PAYMENT_DETAILS.items():
        print(f"[{method}] {number}")

    # Catatan: QRIS tidak bisa ditampilkan di terminal, jadi kita berikan tautan
    print("\n[INFO] Untuk QRIS, gunakan tautan ini:")
    print("https://catbox.moe/u/placeholder.png")
    
    # Konfirmasi pembayaran
    input("\nSetelah transfer, tekan Enter untuk melanjutkan...")

    # Simpan data ke file
    submissions = load_submissions()
    new_submission = {
        'phone_number': phone_number,
        'case': selected_case['name'],
        'price': selected_case['price'],
        'timestamp': datetime.datetime.now().isoformat(),
    }
    submissions.append(new_submission)
    save_submissions(submissions)

    # Buat tautan chat WhatsApp
    wa_message = f"Halo seller, saya sudah mengirimkan form unbanned dengan nomor {phone_number} dan kasus {selected_case['name']}."
    wa_link = f"https://wa.me/{SELLER_WA_NUMBER}?text={wa_message.replace(' ', '%20')}"

    print("\n--- Pengajuan Selesai ---")
    print("Data Anda telah disimpan. Silakan hubungi seller untuk konfirmasi.")
    print("Salin dan buka tautan di bawah ini di browser Anda:")
    print("\n" + wa_link + "\n")
    
    input("Tekan Enter untuk kembali ke menu...")

def admin_view_submissions():
    """Menampilkan data pengajuan untuk admin setelah memasukkan PIN."""
    clear_screen()
    show_header("Dashboard Admin")
    
    hashed_pin = load_pin_hash()
    if not hashed_pin:
        print("[!] File PIN admin tidak ditemukan. Harap atur PIN terlebih dahulu.")
        print("Jalankan skrip dengan perintah: python your_script_name.py --setup-pin")
        input("\nTekan Enter untuk kembali ke menu...")
        return

    input_pin = input("Masukkan PIN admin: ")
    if hash_pin(input_pin) != hashed_pin:
        print("\n[!] PIN salah.")
        input("Tekan Enter untuk kembali ke menu...")
        return

    # Jika PIN benar, lanjutkan ke dashboard
    submissions = load_submissions()
    if not submissions:
        print("\n[INFO] Belum ada pengajuan yang masuk.")
        input("\nTekan Enter untuk kembali ke menu...")
        return

    print(f"\nJumlah pengajuan: {len(submissions)}")
    print("-" * 70)
    print(f"{'No. WA':<15} | {'Kasus':<18} | {'Harga':<12} | {'Waktu Pengajuan':<20}")
    print("-" * 70)

    # Menampilkan data
    for sub in submissions:
        phone = sub['phone_number']
        case = sub['case']
        price = f"Rp {sub['price']:,}"
        timestamp = datetime.datetime.fromisoformat(sub['timestamp']).strftime('%Y-%m-%d %H:%M:%S')
        print(f"{phone:<15} | {case:<18} | {price:<12} | {timestamp:<20}")
    
    print("-" * 70)
    input("\nTekan Enter untuk kembali ke menu...")


def main_menu():
    """Menampilkan menu utama."""
    while True:
        clear_screen()
        show_header("Bisnis Unbanned WA")
        print("[1] Ajukan Unbanned (Untuk Buyer)")
        print("[2] Lihat Pengajuan (Untuk Admin)")
        print("[3] Keluar")
        
        choice = input("\nPilihan Anda (angka): ")

        if choice == '1':
            user_submit_form()
        elif choice == '2':
            admin_view_submissions()
        elif choice == '3':
            print("Terima kasih. Sampai jumpa!")
            break
        else:
            print("[!] Pilihan tidak valid. Silakan coba lagi.")
            input("Tekan Enter untuk melanjutkan...")

if __name__ == "__main__":
    # Menangani argumen baris perintah untuk setup PIN
    if len(sys.argv) > 1 and sys.argv[1] == '--setup-pin':
        setup_pin_mode()
    else:
        main_menu()

