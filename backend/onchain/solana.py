import os, httpx
from typing import Optional

HELIUS_RPC = os.getenv("HELIUS_RPC", "https://api.mainnet-beta.solana.com")

async def rpc_call(method: str, params: list):
    async with httpx.AsyncClient(timeout=httpx.Timeout(10, connect=5)) as client:
        r = await client.post(HELIUS_RPC, json={
            "jsonrpc": "2.0", "id": 1, "method": method, "params": params
        })
        r.raise_for_status()
        data = r.json()
        if "error" in data:
            raise RuntimeError(data["error"])
        return data.get("result")

async def get_account_info(address: str):
    return await rpc_call("getAccountInfo", [address, {"encoding": "jsonParsed"}])

async def get_program_accounts(program_id: str):
    return await rpc_call("getProgramAccounts", [program_id, {"encoding": "jsonParsed", "limit": 10}])

async def get_token_accounts_by_owner(owner: str):
    return await rpc_call("getTokenAccountsByOwner", [owner, {"programId": "TokenzQdBNbLqP5VEh89ASGF8P25BN8cGxqZ"}, {"encoding": "jsonParsed"}])

async def get_signature_statuses(signatures: list[str]):
    return await rpc_call("getSignatureStatuses", [signatures, {"searchTransactionHistory": True}])

async def get_slot():
    return await rpc_call("getSlot", [])
