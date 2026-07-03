/**
 * SolTrust SDK — Couche de confiance Solana
 * Usage:
 *   import { SolTrust } from './soltrust.js';
 *   const st = new SolTrust({ apiBase: 'http://localhost:8000' });
 *   const res = await st.scoreWallet({ address: '7xKX...' });
 */
export class SolTrust {
  constructor(opts = {}) {
    this.apiBase = opts.apiBase || '';
    this.merchantCache = new Map();
  }
  async _post(path, payload) {
    const r = await fetch(this.apiBase + path, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload || {}),
    });
    if (!r.ok) throw new Error('SolTrust API ' + r.status);
    return r.json();
  }
  async scoreWallet(ctx) {
    return this._post('/score/wallet', ctx);
  }
  async scoreMerchant(ctx) {
    return this._post('/score/merchant', ctx);
  }
  async listMerchants() {
    const r = await fetch(this.apiBase + '/merchants');
    if (!r.ok) throw new Error('SolTrust API ' + r.status);
    return r.json();
  }
  async registerMerchant({ address, name, verified = false }) {
    return this._post('/merchants', { address, name, verified });
  }
  async authWallet({ address }) {
    return this._post('/auth/wallet', { address });
  }
  /**
   * RPC Solana helper (Helius / public RPC)
   */
  async getAccountInfo(rpcUrl, address) {
    const body = {
      jsonrpc: '2.0',
      id: 1,
      method: 'getAccountInfo',
      params: [address, { encoding: 'jsonParsed' }],
    };
    const r = await fetch(rpcUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    const data = await r.json();
    return data.result;
  }
}
