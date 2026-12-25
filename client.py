# Nama : Fadillah Akbar
# NPM : 25782039
# Kelas : TRI 2B


import requests
import sys

BASE_URL = "http://127.0.0.1:5000/api"

STATE = {
    'token': None,
    'role_type': None
}


def get_headers():
    if STATE['token']:
        return {'Authorization': f"Bearer {STATE['token']}"}
    return {}

# ==========================================
# CHECKPOINT 5: INTEGRASI HTTP REQUEST
# ==========================================


def login():
    """
    Melakukan login ke server dan menyimpan token serta role pengguna.
    """
    print("\n--- LOGIN SISTEM ---")
    username = input("Username: ")
    password = input("Password: ")

    data = {
        "username": username,
        "password": password
    }

    try:
        response = requests.post(
            f"{BASE_URL}/login",
            json=data
        )

        hasil = response.json()

        if response.status_code == 200:
            STATE["token"] = hasil["access_token"]
            STATE["role_type"] = hasil["role_type"]

            print("\nLogin berhasil!")
            print(f"Role : {STATE['role_type']}")

        else:
            print(f"\nLogin gagal ({response.status_code})")
            print(hasil["message"])

    except requests.exceptions.ConnectionError:
        print("Server belum dijalankan.")


def view_polls():
    """
    Menampilkan seluruh polling.
    """
    print("\n--- DAFTAR POLLING ---")

    response = requests.get(
        f"{BASE_URL}/polls",
        headers=get_headers()
    )

    hasil = response.json()

    if response.status_code == 200:

        for poll in hasil["polls"]:
            print(f"\nID       : {poll['id']}")
            print(f"Question : {poll['question']}")
            print(f"A        : {poll['option_a']}")
            print(f"B        : {poll['option_b']}")
            print(f"Status   : {poll['status_polling']}")

    else:
        print(hasil["message"])


def create_poll():
    """
    Membuat polling baru.
    """
    print("\n--- BUAT POLLING (ADMIN) ---")
    question = input("Pertanyaan: ")
    opt_a = input("Teks Opsi A: ")
    opt_b = input("Teks Opsi B: ")

    response = requests.post(
        f"{BASE_URL}/polls",
        headers=get_headers(),
        json={
            "question": question,
            "option_a": opt_a,
            "option_b": opt_b
        }
    )

    hasil = response.json()

    print(hasil["message"])


def archive_poll():
    """
    Mengarsipkan polling.
    """
    print("\n--- ARSIPKAN POLLING (ADMIN) ---")
    poll_id = input("Masukkan ID Polling yang akan diarsipkan: ")

    response = requests.patch(
        f"{BASE_URL}/polls/{poll_id}/archive",
        headers=get_headers()
    )

    hasil = response.json()

    print(hasil["message"])


def vote():
    """
    Melakukan voting.
    """
    print("\n--- LAKUKAN VOTE ---")
    poll_id = input("Masukkan ID Polling: ")
    choice = input("Pilihan Anda (A/B): ").upper()
    platform = input("Platform: ")

    response = requests.post(
        f"{BASE_URL}/votes",
        headers=get_headers(),
        json={
            "poll_id": int(poll_id),
            "choice": choice,
            "client_platform": platform
        }
    )

    hasil = response.json()

    print(hasil["message"])

# ==========================================
# CHECKPOINT 4: STRUKTUR MENU DINAMIS
# ==========================================


def main():
    """
    Fungsi utama untuk menampilkan menu CLI berdasarkan role pengguna.
    """
    while True:

        if not STATE['token']:
            print("\n=== E-POLLING SYSTEM ===")
            print("1. Login")
            print("2. Keluar")
            pilihan = input("Pilih menu: ")

            if pilihan == '1':
                login()

            elif pilihan == '2':
                print("Keluar dari aplikasi.")
                sys.exit()

            else:
                print("Pilihan tidak valid.")

        elif STATE["role_type"] == "ADMIN":

            print("\n===== MENU ADMIN =====")
            print("1. Lihat Polling")
            print("2. Buat Polling")
            print("3. Arsipkan Polling")
            print("4. Logout")

            pilihan = input("Pilih menu : ")

            if pilihan == "1":
                view_polls()

            elif pilihan == "2":
                create_poll()

            elif pilihan == "3":
                archive_poll()

            elif pilihan == "4":
                STATE["token"] = None
                STATE["role_type"] = None
                print("Logout berhasil.")

            else:
                print("Menu tidak tersedia.")

        elif STATE["role_type"] == "VOTER":

            print("\n===== MENU VOTER =====")
            print("1. Lihat Polling")
            print("2. Vote")
            print("3. Logout")

            pilihan = input("Pilih menu : ")

            if pilihan == "1":
                view_polls()

            elif pilihan == "2":
                vote()

            elif pilihan == "3":
                STATE["token"] = None
                STATE["role_type"] = None
                print("Logout berhasil.")

            else:
                print("Menu tidak tersedia.")


if __name__ == '__main__':
    main()
