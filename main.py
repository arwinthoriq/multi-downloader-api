from fastapi import FastAPI, HTTPException
import yt_dlp

app = FastAPI(title="Multi-Platform Downloader API 2026")

@app.get("/api/download")
async def download_video(url: str):
    if not url:
        raise HTTPException(status_code=400, detail="URL harus diisi")

    # Konfigurasi yt-dlp
    ydl_opts = {
        'format': 'best',
        'quiet': True,
        'no_warnings': True,
        'skip_download': True, # Kita hanya butuh data, bukan mendownload ke server
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Ekstrak informasi metadata
            info = ydl.extract_info(url, download=False)
            
            # Memproses hasil berdasarkan jenis konten (Foto atau Video)
            # Catatan: yt-dlp secara otomatis menangani Reels, Shorts, TikTok, FB
            download_url = info.get('url')
            title = info.get('title', 'Tidak ada judul')
            description = info.get('description', 'Tidak ada deskripsi')
            thumbnail = info.get('thumbnail')
            
            # Jika konten berupa album/foto (sering terjadi di IG)
            if 'entries' in info:
                # Ambil item pertama jika itu playlist/album
                entry = info['entries'][0]
                download_url = entry.get('url')
                title = entry.get('title')

            return {
                "status": "success",
                "platform": info.get('extractor_key'),
                "title": title,
                "description": description,
                "thumbnail": thumbnail,
                "download_url": download_url,
                "media_type": "video" if not info.get('ext') in ['jpg', 'png', 'webp'] else "image"
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
