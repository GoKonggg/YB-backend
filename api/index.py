# =================================================================
# 1. IMPORT LIBRARY
# =================================================================
import os
from flask import Flask, jsonify, request
from flask_cors import CORS # <--- TAMBAHAN BARU
from dotenv import load_dotenv
from fatsecret import Fatsecret

# =================================================================
# 2. SETUP & KONFIGURASI APLIKASI
# =================================================================

# Memuat semua isi file .env agar bisa diakses oleh Python
load_dotenv()

# Inisialisasi aplikasi web Flask kita
app = Flask(__name__)
CORS(app) # <--- TAMBAHAN BARU: Mengizinkan request dari frontend

# Ambil API keys dari variabel yang sudah dimuat oleh load_dotenv()
API_KEY = os.getenv('FATSECRET_API_KEY')
API_SECRET = os.getenv('FATSECRET_API_SECRET')

# Pemeriksaan keamanan: pastikan API keys ada sebelum melanjutkan
if not API_KEY or not API_SECRET:
    raise ValueError("API Key/Secret FatSecret tidak ditemukan. Mohon set di file .env")

# Inisialisasi client Fatsecret untuk digunakan di semua endpoint
fs = Fatsecret(API_KEY, API_SECRET)


# =================================================================
# 3. ENDPOINTS (ROUTE) API
# =================================================================

# Endpoint dasar untuk mengecek apakah server berjalan
@app.route("/")
def index():
    return "Selamat datang di Food API Backend! Server berjalan."


# Endpoint untuk mencari makanan berdasarkan kata kunci
@app.route("/api/makanan/cari", methods=['GET'])
def cari_makanan():
    query = request.args.get('q', None)
    if not query:
        return jsonify({"error": "Parameter 'q' (query) dibutuhkan."}), 400
    try:
        makanan_ditemukan = fs.foods_search(query)
        return jsonify(makanan_ditemukan)
    except Exception as e:
        return jsonify({"error": f"Terjadi kesalahan saat menghubungi Fatsecret: {str(e)}"}), 500


# Endpoint untuk mendapatkan detail satu makanan berdasarkan ID
@app.route("/api/makanan/detail/<int:food_id>", methods=['GET'])
def detail_makanan(food_id):
    try:
        detail = fs.food_get(food_id)
        if 'error' in detail:
            return jsonify({"error": detail['error']['message']}), 404
        return jsonify(detail)
    except Exception as e:
        return jsonify({"error": f"Terjadi kesalahan internal: {str(e)}"}), 500


# =================================================================
# 4. MENJALANKAN SERVER
# =================================================================
if __name__ == '__main__':
    app.run(debug=True)