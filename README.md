# Pairthing

HP dan PC, foldernya sama — tersinkron langsung antar perangkat, tanpa
cloud, tanpa akun, tanpa kirim file lewat WA.

Repo ini hanya berisi **patch + workflow build**. Kode aslinya diambil
saat build dari upstream pada commit terkunci:

| Bagian | Upstream | Commit terkunci | Lisensi |
|---|---|---|---|
| Android | researchxxl/syncthing-android (Syncthing-Fork) | `4ef0b4c` | MPL-2.0 |
| Windows | GermanCoding/SyncTrayzor (SyncTrayzor v2) | `7894a56` | MIT |
| Inti sinkron | syncthing/syncthing | submodule Android; Windows mengunduh binary resmi v2.2.0 + verifikasi checksum | MPL-2.0 |

Inti Syncthing **tidak di-fork**. Pairthing berbasis Syncthing-Fork dan
SyncTrayzor; nama dan ikon Pairthing (cincin empat, satu segmen emas)
adalah milik sendiri. Atribusi upstream tetap ditampilkan di dalam
aplikasi (About / lisensi / versi inti).

## Yang diubah patch

- Nama **Pairthing** di semua label yang terlihat pengguna (HP + PC),
  ikon cincin emas jadi launcher Android, ikon tray Windows, logo dalam
  aplikasi, banner, dan gambar wizard installer
  (`assets/pairthing.svg`, digenerate ulang saat build oleh
  `scripts/make_icons.py`).
- Tampilan simpel sesuai demo yang di-ACC 29 Des 2026 sebatas patch:
  bahasa Indonesia/English, warna teal-hijau + aksen emas, istilah
  teknis inti tetap di pengaturan lanjutan. Kata-kata UI di luar demo
  tidak diubah selain nama Pairthing.
- Android: `applicationId = com.yandu.simpul` dipertahankan supaya
  pemasangan lama ter-upgrade di tempat (pairing tidak hilang), build
  arm64 saja.
- Windows: `Pairthing.exe` + `PairthingSetup-x64.exe`, AppId installer
  dipertahankan (upgrade di tempat), folder data tetap
  `%APPDATA%\Simpul` supaya konfigurasi/pairing lama tidak hilang.
- Laporan pemakaian (usage) ditolak permanen, crash reporting mati,
  auto-upgrade inti dan update checker penulis mati. URL penulis diganti
  ke repo ini.
- **Discovery + relay publik tetap menyala** — itu yang membuat HP di
  kantor ketemu PC di rumah. Isi file terenkripsi ujung-ke-ujung; relay
  tidak bisa membaca isi, discovery hanya tahu device ID + IP.
- Izin Android: `READ_SYNC_SETTINGS` yang tidak terpakai dibuang.
  `MANAGE_EXTERNAL_STORAGE` dipertahankan karena perlu untuk sinkron
  folder bebas di luar folder aplikasi (mis. folder foto). Izin lokasi
  hanya dipakai untuk syarat jalan berdasarkan SSID WiFi; boleh ditolak
  kalau fitur itu tidak dipakai.

Catatan Windows: usage/crash inti diatur dari konfigurasi inti. Saat
pertama jalan, tolak tawaran usage reporting di GUI, dan matikan crash
reporting di Settings GUI bila masih menyala. Upgrade inti sudah
dilarang dari Pairthing (`SyncthingDenyUpgrade=true`).

## Build

Tab **Actions → Build Pairthing → Run workflow** (atau push ke `main`).
Hasilnya diterbitkan sebagai rilis GitHub `pairthing-<nomor build>`:

- APK Android arm64 (±18 MB)
- `PairthingSetup-x64.exe` (±190 MB, ada Chromium tertanam dari
  wrapper; SmartScreen akan memperingatkan karena belum ditandatangani
  Authenticode)

### Secrets yang dibutuhkan (Settings → Secrets and variables → Actions)

| Secret | Isi |
|---|---|
| `SIMPUL_KEYSTORE_BASE64` | file keystore rilis `.p12` dalam base64 |
| `SIMPUL_KEYSTORE_PASSWORD` | password keystore (alias key: `simpul`) |

Nama secret dipertahankan dari nama lama supaya tidak perlu dibuat
ulang. Tanpa secrets itu APK tetap dibangun tapi tidak ditandatangani
(tidak bisa dipasang normal). Keystore jangan pernah di-commit.

## Tes pairing HP ↔ PC

1. Pasang Pairthing di PC dan HP, buka dua-duanya.
2. Di PC: menu perangkat → tampilkan ID (QR). Di HP: tambah perangkat,
   scan QR itu. Setujui permintaan koneksi di PC.
3. Di HP: tambah folder (mis. folder foto), bagikan ke PC. Di PC:
   terima, pilih folder tujuan.
4. Taruh file uji di folder HP — harus muncul di PC dalam hitungan
   detik di WiFi yang sama. Ulangi dengan HP di data seluler untuk
   menguji jalur discovery+relay.
5. Aktifkan versioning folder (file terhapus/tertimpa disimpan versi
   lamanya) dan buat folder foto dari HP **send-only**, karena hapus
   file ikut tersinkron.

Device ID jangan disebar; verifikasi ID saat pairing dengan scan QR
langsung.
