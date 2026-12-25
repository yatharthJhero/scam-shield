# What only you can do

Nothing here costs money. **Never enter a card.** If a site insists on one, stop.

## 1. Put it online (about 30 to 45 minutes)

The website and API are not online yet, because this computer has no login for Vercel, Render or Neon.

**A. Database (Neon)**
1. Open https://neon.com and sign up with GitHub.
2. Create a project named `scam-shield`. Choose the Singapore region if it is offered.
3. Press **Connect** and copy the connection string that starts with `postgresql://`. Treat it like a password: paste it only into Render.

**B. API (Render)**
1. Open https://render.com and sign up with GitHub.
2. **New** → **Blueprint** → choose the repository `scam-shield`. Render reads `render.yaml`.
3. For `DATABASE_URL` paste the Neon string. For `ALLOWED_ORIGINS` write `http://localhost:3000` for now.
4. Apply. When it is done, open `https://YOUR-API.onrender.com/api/v1/health`. It should say `"status":"ok"`.

**C. Website (Vercel)**
1. Open https://vercel.com and sign up with GitHub (Hobby plan).
2. **Add New** → **Project** → import `scam-shield`.
3. Set **Root Directory** to `frontend`.
4. Add the environment variable `NEXT_PUBLIC_API_URL` = `https://YOUR-API.onrender.com` (no slash at the end).
5. Deploy and copy the website address.

**D. Connect them**
1. Render → your service → **Environment** → set `ALLOWED_ORIGINS` to the website address, for example `https://scam-shield.vercel.app` → save.
2. Open the website and press a sample.

**E. Create your admin account** (from this computer, in PowerShell)

```powershell
cd "C:\Users\yatha\OneDrive\Desktop\Claude Projects\scam-shield\backend"
$env:DATABASE_URL = Read-Host "Paste the Neon string"
.venv\Scripts\python -m app.create_admin
Remove-Item Env:DATABASE_URL
```

Then log in at `https://YOUR-SITE/admin`.

**F. Check the request limit.** `TRUSTED_PROXY_HOPS` must match how many proxies Render has. Run this:

```powershell
1..35 | % { try { (Invoke-WebRequest "https://YOUR-API.onrender.com/api/v1/stats" -Headers @{"X-Forwarded-For"="1.2.3.$_"} -UseBasicParsing).StatusCode } catch { $_.Exception.Response.StatusCode.value__ } }
```

The last answers should be 429. If all are 200, the fake address was believed: lower `TRUSTED_PROXY_HOPS` by one and try again. If a friend on another network is blocked at the same time as you, raise it by one.

**G.** Put the website address at the top of `README.md` and in the **About** box on GitHub.

## 2. Read the Hindi

It was written by an AI. Please read it as your parents would, and change what sounds unnatural:
`frontend/src/content/strings.ts`, `help.ts`, `learn.ts`, `about.ts`, and the Hindi texts in `backend/app/engine/rule_catalog.py`, `advice.py`, `urls.py` and `upi.py`. Start with **Help now**: it matters most.

## 3. Open these official pages once

They could only be confirmed through a search engine: the three UPI pages and the PM's address in [SOURCES.md](SOURCES.md).

## 4. Try it on a real phone

Tests used a simulated phone. Please try a photo of a QR code and a WhatsApp screenshot on a real one.

## 5. Optional

- Datasets on Kaggle need a login and were skipped.
- A transformer model needs several GB of free disk space. Your drive has about 1 GB left.
- Real, anonymous Hindi and Hinglish scam messages would improve the weakest part most. Ask permission and remove names first.
