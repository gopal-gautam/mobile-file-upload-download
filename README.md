# Mobile File Upload

A simple personal tool to transfer files between my phone and PC over the local network — no cloud, no accounts, no fuss.

I built this because I was tired of emailing files to myself or fiddling with cables. Run it on your PC, open the URL on your phone, done.

## What it does

- Upload files from your phone (tap to pick, or use the camera)
- Paste a screenshot or copied image directly from clipboard
- Browse folders on your PC and download files to your phone
- Works as a PWA — tap "Add to Home Screen" on your phone for quick access

## Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # edit upload/download paths if needed
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The frontend is a progressive web app and it only works if there is SSL. you can generate ssl and run app over HTTPS

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --ssl-keyfile .\localhost-key.pem --ssl-certfile .\localhost-cert.pem --reload
```

If you're using windows you can generate self-signed certificate using this powershell command

```powershell
Remove-Item "localhost*.pem", "localhost.pfx" -ErrorAction SilentlyContinue

# Create cert
$cert = New-SelfSignedCertificate -DnsName "localhost", "127.0.0.1" -CertStoreLocation "Cert:\CurrentUser\My" -KeyLength 2048 -KeyExportPolicy Exportable -NotAfter (Get-Date).AddYears(1)

# Export DER cert
Export-Certificate -Cert $cert -FilePath "localhost.der" -Type CERT

# Convert DER to PEM using certutil
certutil -encode localhost.der localhost-cert.pem

# Export PFX for key extraction
$pwd = ConvertTo-SecureString -String "password" -Force -AsPlainText
Export-PfxCertificate -Cert $cert -FilePath "localhost.pfx" -Password $pwd

# Extract clean private key PEM using OpenSSL
.\openssl.exe pkcs12 -in localhost.pfx -nocerts -nodes -out localhost-key.pem -password pass:password

# Cleanup temp files
Remove-Item localhost.der, localhost.pfx
```

Then on your phone open `http://<your-pc-ip>:8000`.

> Your phone and PC need to be on the same Wi-Fi network.

## Configuration

Edit `backend/.env`:

```
UPLOAD_PATH=uploads           # where uploaded files land
DOWNLOAD_ROOT_PATH=downloads  # root folder exposed in the file browser
```

Both paths are relative to the `backend/` directory, or you can use absolute paths.

## Project structure

```
backend/
  app/
    config/     # settings (pydantic-settings + .env)
    routes/     # upload, files, download endpoints
    services/   # path safety, filename sanitisation
    main.py
  requirements.txt
  .env.example
frontend/
  index.html   # single-file mobile web app
  manifest.json
  sw.js
  icon.svg
```

## Security notes

- Path traversal is blocked server-side — the file browser and download endpoint can only access files under `DOWNLOAD_ROOT_PATH`
- Uploaded filenames are sanitised before being written to disk
- Intended for **local network use only** — there is no authentication

## License

MIT — see [LICENSE](LICENSE).
