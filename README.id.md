<div align="center">
  <img src="frontend/images/logo.png" alt="Logo ZEDD" width="96">
  <h1>ZEDD</h1>
  <p><strong>Tempel tautan. Video atau MP3-nya tersimpan di komputer, atau langsung di Google Drive kamu.</strong></p>
  <p><a href="README.md">English</a> | Bahasa Indonesia</p>
</div>

![Halaman ZEDD: kolom tautan, pilihan jenis dan tujuan, serta bilah progres](docs/screenshot.jpg)

ZEDD adalah halaman web kecil untuk [yt-dlp](https://github.com/yt-dlp/yt-dlp) yang berjalan di komputermu sendiri. Tidak perlu hafal perintah terminal, dan tidak lewat situs pengunduh pihak ketiga.

## Fitur

- **Langsung bisa dipakai.** Simpan ke komputer tidak butuh akun atau kunci API.
- **Tersambung ke Google Drive.** Login sekali, file masuk ke folder Drive lengkap dengan tautannya.
- **Video atau MP3**, dengan progres langsung.
- **Lebih dari 1000 situs**, lewat yt-dlp.
- **Terjaga privasinya.** Server hanya bisa dibuka dari komputermu. Token Google hanya ada di memorinya, dan ZEDD hanya bisa melihat file Drive yang dibuatnya sendiri.
- **Tampilan Indonesia dan Inggris.**

## Mulai cepat

Siapkan [Python](https://www.python.org/downloads/) 3.10 atau lebih baru.

```bash
git clone https://github.com/zekkstore-dev/ZEDD-Zekk-External-Downloader-Drive.git
cd ZEDD-Zekk-External-Downloader-Drive
```

| Sistem | Jalankan |
|---|---|
| Windows | Klik dua kali `start.bat`. FFmpeg ikut diunduh bila belum ada. |
| Linux, macOS | `./start.sh`. Pasang FFmpeg untuk kualitas terbaik dan MP3. |

Browser membuka <http://localhost:8000>. File tersimpan di `Downloads/ZEDD`.

Sebagian video YouTube juga membutuhkan [Deno](https://deno.com) atau [Node.js](https://nodejs.org). ZEDD memakainya otomatis bila terpasang.

## Simpan ke Google Drive (opsional)

1. Buat proyek di [Google Cloud Console](https://console.cloud.google.com/projectcreate) lalu aktifkan [Google Drive API](https://console.cloud.google.com/apis/library/drive.googleapis.com).
2. Atur layar persetujuan (consent screen) dan tambahkan akun Google kamu sebagai test user.
3. Buat [OAuth client ID](https://console.cloud.google.com/apis/credentials/oauthclient) jenis **Web application** dengan redirect URI `http://localhost:8000/auth/callback`.
4. Isi client ID dan secret di `backend/.env`, lalu jalankan ulang ZEDD.

File diunduh dulu ke folder sementara, diunggah ke Drive, lalu dihapus dari komputer.

Daftar pengaturan dan cara kerjanya ada di [README bahasa Inggris](README.md#settings).

## Ikut berkontribusi

Ide dan perbaikan diterima dengan senang hati, lihat [CONTRIBUTING.md](CONTRIBUTING.md). Kalau ZEDD membantumu, satu bintang membuat orang lain lebih mudah menemukannya.

## Pakai dengan bijak

Unduh hanya konten milikmu, yang berlisensi bebas, atau yang kamu punya izinnya. Ikuti ketentuan tiap situs dan hukum hak cipta.

## Lisensi

[MIT](LICENSE). ZEDD dikelola oleh [Zakaria Mujur Prasetyo](https://github.com/ZekkCode), kelanjutan dari [Download-Video-Lewat-Network-Capture](https://github.com/ZekkCode/Download-Video-Lewat-Network-Capture).
