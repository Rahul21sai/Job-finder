# Reaching Req Radar from your phone

The engine stays on this machine. `pdflatex`, MiKTeX, the venv and the database
all already work here, and nothing about them survives a move to serverless — 
Vercel functions cannot run a TeX engine. So the job is not "deploy it", it is
"reach it".

**`jf serve` binds to `127.0.0.1` on purpose and should stay that way.** Both
options below connect *out* from this machine, so the app never needs to listen
on `0.0.0.0` or have a port forwarded. Do not change the bind address.

---

## ⚠ Read this before you run any tunnel command

The command every tutorial shows first is:

```bash
cloudflared tunnel --url http://localhost:8765
```

That is a **quick tunnel**. It works in ten seconds, needs no account — and
publishes the app at a public `trycloudflare.com` URL **with no authentication at
all.** Anyone who has or guesses that URL gets:

- your résumé PDFs, including your phone number
- every application you have prepared and its outcome
- your referral contacts, if you have loaded any
- a **Tailor** button that spends your API credits

Do not use it for anything but a throwaway test on a machine holding no real
data. Both options below put a real identity check in front.

---

## Option A — Tailscale (recommended if you do not own a domain)

No public URL exists at all. The app is reachable only by devices signed into
your own tailnet, which is a stronger position than a public URL behind a login:
there is nothing to find, scan or brute-force.

```bash
winget install --id tailscale.tailscale
```

Then sign in on this machine and on your phone (same account), and start the app:

```bash
.venv/Scripts/python.exe jf.py serve
```

On your phone, open `http://<this-machine-name>:8765` — Tailscale resolves the
machine name inside your tailnet. `tailscale status` prints the name and IP.

Free for personal use, up to 100 devices. Works on cellular, no port forwarding,
no domain, no certificate to manage.

**If you want HTTPS and a nicer hostname**, add:

```bash
tailscale serve --bg 8765
```

That publishes it at `https://<machine>.<your-tailnet>.ts.net` with a real
certificate, still only inside your tailnet.

---

## Option B — Cloudflare Tunnel + Access (if you own a domain on Cloudflare)

Gives a real public hostname with Google or GitHub sign-in in front. **Requires a
domain already added to your Cloudflare account** — a named tunnel needs a DNS
record to route to, which is the part the quick-tunnel shortcut skips.

```bash
winget install --id Cloudflare.cloudflared
cloudflared tunnel login
cloudflared tunnel create reqradar
cloudflared tunnel route dns reqradar radar.yourdomain.com
```

Create `%USERPROFILE%\.cloudflared\config.yml`:

```yaml
tunnel: reqradar
credentials-file: C:\Users\NagaSaiRahulVudumula\.cloudflared\reqradar.json
ingress:
  - hostname: radar.yourdomain.com
    service: http://127.0.0.1:8765
  - service: http_status:404
```

Run it:

```bash
cloudflared tunnel run reqradar
```

**Then add the access policy, which is the whole point** — in the Cloudflare
dashboard under Zero Trust → Access → Applications, add a self-hosted app for
`radar.yourdomain.com` with a policy allowing only your own email. Without this
step the hostname is public.

---

## Keeping it running

Neither option makes the machine always-on, so a scheduled scan only runs while
this machine is awake. That is the accepted trade of keeping the engine here:
zero hosting cost and a working TeX install, in exchange for the laptop being on.

For a daily scan, Windows Task Scheduler is enough:

```
Program:   C:\Users\NagaSaiRahulVudumula\Downloads\job finder\.venv\Scripts\python.exe
Arguments: jf.py find --limit 40
Start in:  C:\Users\NagaSaiRahulVudumula\Downloads\job finder
Trigger:   daily, 08:00. Tick "Run task as soon as possible after a
           scheduled start is missed" so a closed lid only delays it.
```

Then `jf digest --send` at 08:30 pushes the brief to Telegram, which is the part
that actually reaches you when the laptop is shut.

**If you later want it always-on**, the move is a container with
`texlive-minimal` on Railway or Fly (~$5/month). The application code does not
change; only the TeX install and the scheduler move. Worth doing only once the
daily rhythm has proved useful.
