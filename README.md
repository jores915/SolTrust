# SolTrust — Trust Engine for Solana

## Stack
- Frontend : PWA vanilla (mobile-first), cam QR, Wallet Connect, API live
- Backend  : FastAPI + PostgreSQL + Redis
- On-chain : Helius RPC, SolanaFM, RugCheck, Bubblegum attestations
- Ops      : Docker Compose, Vercel, Sentry, Dune dashboards

## Status
Squelette produit commercialisable créé localement sous `/home/lionel/soltrust/`.
- backend/ : API FastAPI placeholder, scoring, auth wallet, Dockerfile
- frontend/: PWA installable, cam QR, Wallet Connect, appel API backend
- scripts/ : init_db.py pour créer tables merchants/attestation
- docker-compose.yml pour lancer db + redis + backend

## Quickstart
```bash
cd /home/lionel/soltrust
cp backend/.env.example backend/.env
docker compose up -d
python scripts/init_db.py
uvicorn backend.main:app --reload --port 8000
```

## Commercialisation
- Pricing : Freemium Wallet Guard + Merchant Scan illimité + API B2B
- SDK white-label pour exchanges/wallets
- Attestation NFT on-chain et analytics merchants
- Score Engine temps réel + IA signaux scam (Twitter/X, SolanaFM)
