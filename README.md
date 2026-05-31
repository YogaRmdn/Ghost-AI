# Ghost AI

AI agent tool untuk **CTF (Capture The Flag)** — CLI wrapper interaktif berbasis [OpenCode](https://opencode.ai).

Dibuat dengan Python oleh **Bang Yog**.

## Fitur

- Prompt interaktif dengan auto-highlight flag CTF (`Kata{...}`)
- Session berkelanjutan — konteks percakapan tetap terjaga
- Spinner animasi saat menunggu respons
- Tampilan kaya dengan **Rich** (panel, border, warna)
- Backend menggunakan **OpenCode** sebagai AI engine

## Prasyarat

- Python 3.10+
- OpenCode CLI (`opencode`) terinstall di PATH

## Instalasi

```bash
git clone https://github.com/YogaRmdn/Ghost-AI.git
cd Ghost-AI
pip install -r requirements.txt
```

## Penggunaan

```bash
python ghost.py
```

Ketik pesan di prompt `Yourself>`, lalu tekan Enter.  
Gunakan `exit`, `quit`, atau `q` untuk keluar.

## Credits

- **Bang Yog** — [GitHub](https://github.com/YogaRmdn)
- Dibangun dengan [OpenCode](https://opencode.ai)
