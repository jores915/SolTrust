import os
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Optional
from onchain.solana import get_account_info, get_signature_statuses

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://soltrust:$SOLTRUST_DB@host:5432/soltrust")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
HELIUS_RPC = os.getenv("HELIUS_RPC", "https://api.mainnet-beta.solana.com")

Base = declarative_base()
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

app = FastAPI(title="SolTrust API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ClientContext(BaseModel):
    address: Optional[str] = None
    program_id: Optional[str] = None
    scam_votes: Optional[int] = 0
    unlimited_approval: Optional[bool] = False
    new_account: Optional[bool] = False
    large_amount: Optional[bool] = False

class ScoreResponse(BaseModel):
    score: int
    verdict: str
    factors: list
    requires_biometric: bool = False
    onchain: Optional[dict] = None

class MerchantCreate(BaseModel):
    address: str
    name: Optional[str] = ""
    verified: bool = False

@app.get("/health")
def health():
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        return {"status": "ok", "db": True, "rpc": HELIUS_RPC}
    except Exception as e:
        return {"status": "degraded", "error": str(e)}

async def enrich_with_onchain(ctx: ClientContext):
    data = {"checked": False}
    if not ctx.address:
        return data
    try:
        info = await get_account_info(ctx.address)
        data["checked"] = True
        data["lamports"] = info.get("lamports")
        data["owner"] = info.get("owner")
        data["executable"] = info.get("executable")
        data["rentEpoch"] = info.get("rentEpoch")
    except Exception as e:
        data["error"] = str(e)
    return data

def assess(ctx: ClientContext) -> ScoreResponse:
    score = 0
    factors = []
    if ctx.program_id:
        if ctx.program_id in ["11111111111111111111111111111111"]:
            score -= 30
            factors.append({"label": "Programme système vérifié", "weight": -30})
        else:
            score += 15
            factors.append({"label": "Programme non vérifié", "weight": 15})
    if ctx.scam_votes and ctx.scam_votes > 0:
        w = min(60, ctx.scam_votes * 25)
        score += w
        factors.append({"label": f"{ctx.scam_votes} signalement(s) scam", "weight": w})
    if ctx.unlimited_approval:
        score += 35
        factors.append({"label": "Approbation illimitée", "weight": 35})
    if ctx.new_account:
        score += 10
        factors.append({"label": "Compte cible très récent", "weight": 10})
    if ctx.large_amount:
        score += 20
        factors.append({"label": ">50% solde en jeu", "weight": 20})
    score = max(0, min(100, score))
    verdict = "block" if score >= 70 else "warn" if score >= 35 else "approve"
    return ScoreResponse(score=score, verdict=verdict, factors=factors, requires_biometric=(verdict == "warn"))

@app.post("/score/wallet", response_model=ScoreResponse)
async def score_wallet(ctx: ClientContext):
    onchain = await enrich_with_onchain(ctx)
    base = assess(ctx)
    base.onchain = onchain
    return base

@app.post("/score/merchant", response_model=ScoreResponse)
async def score_merchant(ctx: ClientContext):
    return assess(ctx)

@app.get("/merchants")
def list_merchants():
    try:
        db = SessionLocal()
        rows = db.execute(text("SELECT id, address, name, verified, created_at FROM merchants ORDER BY created_at DESC LIMIT 50")).fetchall()
        db.close()
        return {"merchants": [dict(r._mapping) for r in rows]}
    except Exception:
        return {"merchants": []}

@app.post("/merchants")
def add_merchant(payload: MerchantCreate):
    try:
        db = SessionLocal()
        db.execute(
            text("INSERT INTO merchants (address,name,verified) VALUES (:a,:n,:v) ON CONFLICT (address) DO UPDATE SET name=:n, verified=:v"),
            {"a": payload.address, "n": payload.name, "v": payload.verified},
        )
        db.commit()
        db.close()
        return {"ok": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/auth/wallet")
def auth_wallet(payload: dict):
    return {"token": "dev-token", "address": payload.get("address")}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
