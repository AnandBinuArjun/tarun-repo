# BlogHub — Vulnerable Web App Lab
 
BlogHub is a **deliberately vulnerable** blog web application (Flask), built for
practising web-security testing. It contains ~20 planted vulnerabilities — SQL
injection, XSS, path traversal, IDOR, XXE, SSRF, open redirects, and more.
 
> **Safety first**
> BlogHub is intentionally insecure. **Run it locally only.** Never expose it to
> the internet, a shared network, or a public IP. Each person runs their own
> private copy on their own machine.
 
## What you need
- **Docker** and **Docker Compose**
- **Git**
Install on Kali / Debian / Ubuntu:
 
```bash
sudo apt update && sudo apt install docker.io docker-compose-plugin git -y
sudo systemctl start docker
```
 
## Get it
 
```bash
git clone https://github.com/RAJESH1428/bloghub-lab.git
cd bloghub-lab
```
 
## Run it
 
Easy way (one command):
 
```bash
./start.sh
```
 
Manual way:
 
```bash
cd source
sudo docker compose up -d
```
 
## Open it
 
In a browser **on the same machine**, go to:
 
```
http://localhost:8000
```
 
`localhost` means *this computer* — it will not open from another device or
another person's browser. That is by design.
 
## Stop it
 
```bash
cd source
sudo docker compose down
```
 
## Troubleshooting
 
| Problem | Fix |
|---|---|
| `docker: command not found` | Install Docker (see "What you need") |
| Page won't load | `sudo docker ps` — is the container up? Then `sudo docker compose logs --tail 40` |
| Opens on the host machine but not another device | Correct — `localhost` is local-only. Keep it that way. |
| Different port | Use whatever port `sudo docker ps` shows (e.g. `0.0.0.0:8000->8000`) |
 
## What's inside
- `source/` — the BlogHub application (Flask app, templates, seeded database)
- `start.sh` — one-command runner
---
*For authorised security practice only. Attack your own local copy — nothing else.*
 
