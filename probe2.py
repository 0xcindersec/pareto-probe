import json, urllib.request, datetime
from Crypto.Hash import keccak
RPCS = ["https://ethereum-rpc.publicnode.com","https://cloudflare-eth.com","https://eth.drpc.org","https://1rpc.io/eth"]
def post(u, body, timeout=6):
    req=urllib.request.Request(u,data=json.dumps(body).encode(),headers={'content-type':'application/json','user-agent':'curl/8'})
    return json.loads(urllib.request.urlopen(req,timeout=timeout).read())
GOOD=[]
for u in RPCS:
    try:
        d=post(u,{"jsonrpc":"2.0","id":1,"method":"eth_blockNumber","params":[]},timeout=5)
        if 'result' in d: GOOD.append(u)
    except Exception: pass
def rpc(method,params):
    for u in GOOD[:2]:
        try:
            d=post(u,{"jsonrpc":"2.0","id":1,"method":method,"params":params},timeout=8)
            if 'result' in d: return d['result']
        except Exception: pass
    return None
TXS={
 "vault_impl_0xbebfc61f":"0x1aeb1556c32ded9d6f32cb1a566c21282b33974d388a8ead937cb71900b73bfe",
 "strategy_impl_0x40eeaff2":"0xe108ec26f6361757f77d33d3a10bb513ca6b7d3dc603e5f0aa984a1c7d6f2039",
 "queue_impl_0x0e1f8268":"0x7c0ff9f26c1e0a8efeac16f11d13eaeacb2cea4795fed661ba1389ca220eeab8",
 "fasanara_vault_deploy":"0x6ae27b7305946b3efd5d7b5edf6c1e63fd27d14191339722b5852e745c927c2f",
 "fasanara_queue_deploy":"0x4e381ba80bf8f00ccc2304c7235b4725b44063e89e0dec88cd86f181f4ceb0d3",
 "adaptive_queue_deploy":"0xa482b252ce977ed834a433cb763e774131af82ffa47517669167ab5e5d71ed72",
 "falconx_vault_deploy":"0xa0e4f657e81f645d9d6510c82d35814128ab4399bd4b23aeacc1b120070f5d07",
 "falconx_queue_deploy":"0x9c34e5591270b9f9f6c11abd7ea842ce34a66bab422f9dc5a42af140fb2a0f7f",
}
out={"block":rpc("eth_blockNumber",[]),"txs":{}}
bt={}
for k,h in TXS.items():
    tx=rpc("eth_getTransactionByHash",[h])
    if not tx or 'blockNumber' not in tx: out["txs"][k]={"err":tx}; continue
    bn=int(tx['blockNumber'],16)
    if bn not in bt:
        b=rpc("eth_getBlockByNumber",[tx['blockNumber'],False])
        bt[bn]=int(b['timestamp'],16) if b else None
    ts=bt[bn]
    out["txs"][k]={"hash":h,"block":bn,"ts":datetime.datetime.fromtimestamp(ts,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') if ts else None}
    print(k,bn,out["txs"][k]["ts"],flush=True)
# current impl code hashes (sha256 of runtime code) for later comparison
IMPL={'vault_impl':'0xbebfc61f871555f846d1f9adeffb9f9d80d13422','strategy_impl':'0x40eeaff2421ceef815e654fdcfd0a274137cde1e','queue_impl':'0x0e1f8268317237cf245509ca103f02b66cfdb378'}
import hashlib
out["code"]={}
for k,a in IMPL.items():
    c=rpc("eth_getCode",[a,"latest"]) or "0x"
    out["code"][k]={"size":(len(c)-2)//2,"sha256":hashlib.sha256(c.encode()).hexdigest(),"prefix":c[:200],"suffix":c[-120:]}
json.dump(out,open("results2.json","w"),indent=1)
print("DONE2",flush=True)
