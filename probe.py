import json, time, urllib.request
from Crypto.Hash import keccak
RPCS = ["https://ethereum-rpc.publicnode.com","https://eth.llamarpc.com","https://cloudflare-eth.com","https://eth.drpc.org","https://1rpc.io/eth","https://rpc.ankr.com/eth","https://rpc.flashbots.net","https://eth-mainnet.public.blastapi.io","https://ethereum.blockpi.network/v1/rpc/public"]
def keccak_hex(s):
    k=keccak.new(digest_bits=256); k.update(s.encode()); return k.hexdigest()
def sel(sig): return '0x'+keccak_hex(sig)[:8]
GOOD=[]
def post(u, body, timeout=5):
    req=urllib.request.Request(u,data=json.dumps(body).encode(),headers={'content-type':'application/json','user-agent':'curl/8'})
    return json.loads(urllib.request.urlopen(req,timeout=timeout).read())
for u in RPCS:
    try:
        d=post(u,{"jsonrpc":"2.0","id":1,"method":"eth_blockNumber","params":[]},timeout=4)
        if 'result' in d: GOOD.append(u); print("GOOD",u,d.get('result'),flush=True)
    except Exception as e:
        print("BAD",u,str(e)[:80],flush=True)
if not GOOD:
    json.dump({"error":"no rpc"},open("results.json","w")); raise SystemExit(0)
def rpc(method,params):
    body={"jsonrpc":"2.0","id":1,"method":method,"params":params}
    for r in range(2):
        for u in GOOD[:3]:
            try:
                d=post(u,body,timeout=8)
                if 'result' in d: return d['result']
            except Exception: pass
    return None
VAULTS = {
 "fasanara_vault":"0xf6223C567F21E33e859ED7A045773526E9E3c2D5","fasanara_strategy":"0xC35D078092872Ec1f2ae82bcd6f0b6b89F0850de","fasanara_lp":"0x45054c6753b4bce40c5d54418dabc20b070f85be","fasanara_queue":"0x0b4F695B05902efc14344d19ED1d0B0E061C8A3E",
 "adaptive_vault":"0x14B8E918848349D1e71e806a52c13D4e0d3246E0","adaptive_strategy":"0xa30bE796FB2BAbF9228359E86A041c14e29f86Fc","adaptive_lp":"0xae7913c672c7F1f76C2a1a0Ac4de97d082681234","adaptive_queue":"0x5eCF8bF9eae51c2FF47FAc8808252FaCd8e36797",
 "falconx_vault":"0x433D5B175148dA32Ffe1e1A37a939E1b7e79be4d","falconx_strategy":"0x17E9Ab2992dfecBe779a06A92a6cDB9fE6aEeEf3","falconx_lp":"0xC26A6Fa2C37b38E549a4a1807543801Db684f99C","falconx_queue":"0x5cC24f44cCAa80DD2c079156753fc1e908F495DC",
 "rockawayx_vault":"0x9cF358aff79DeA96070A85F00c0AC79569970Ec3","rockawayx_strategy":"0x3Fc0265E92EeafED0cCd9F8621764Ce0981882cE","rockawayx_lp":"0xEC6a70F62a83418c7fb238182eD2865F80491a8B","rockawayx_queue":"0xBC6cffAFC8F98d7DF780cE05fA55e14781C1C14D",
 "m1_vault":"0x7A4E728B9fEbec04de724821eb9056828C2D1c06","m1_strategy":"0xf6b24eC487680Aa3716f0DAEfB9264419b429384","m1_lp":"0x9372a533Db980bD9591D3c7C457dC220Bf1A0Ab4",
 "twoprime_vault":"0x338e0a8008364a4d5139cB49E00e93bDb51290d6","twoprime_strategy":"0x74E862277B5BEC233E2f1b0272CE1e215462507a","twoprime_lp":"0xD1624bb76743dd8dC8D8043246e7338A5CD23772","twoprime_queue":"0x2Cd361544a3647Ab16A983cA2576f084abEA80D0",
}
VAULT_GETTERS = ["token()","strategy()","strategyToken()","AATranche()","BBTranche()","priceAA()","priceBB()","lastNAVAA()","lastNAVBB()","isBBDepositEnabled()","paused()","owner()","guardian()","oneToken()","trancheAPRSplitRatio()","fee()","managementFee()","getContractValue()","pendingManagementFees()","unclaimedFees()","latestHarvestBlock()","queue()","epochQueue()","writeOff()","orchestrator()","keyringWhitelist()","programmableBorrower()","getCurrentAARatio()","minAprSplitAYS()","isAYSActive()","skipDefaultCheck()"]
OTHER_GETTERS = ["owner()","totalSupply()","decimals()","symbol()","name()","borrower()","epochNumber()","cdo()","CDO()","token()","amplifier()","strategyToken()","decimals()","asset()","underlying()","queue()","writeOff()","orchestrator()"]
IMPL_SLOT='0x'+format((int(keccak_hex("eip1967.proxy.implementation"),16)-1)%(1<<256),'064x')
ADMIN_SLOT='0x'+format((int(keccak_hex("eip1967.proxy.admin"),16)-1)%(1<<256),'064x')
out={"block": rpc("eth_blockNumber",[]), "rpc": GOOD, "slots":{"impl":IMPL_SLOT,"admin":ADMIN_SLOT}, "addrs":{}}
def call(addr,sig):
    try: res=rpc("eth_call",[{"to":addr,"data":sel(sig)},"latest"])
    except Exception: res=None
    return res if res and res!='0x' else None
for name,addr in VAULTS.items():
    code=rpc("eth_getCode",[addr,"latest"])
    rec={"addr":addr,"codesize":(len(code)-2)//2 if code else None,"impl":rpc("eth_getStorageAt",[addr,IMPL_SLOT,"latest"]),"admin":rpc("eth_getStorageAt",[addr,ADMIN_SLOT,"latest"]),"ethbal":rpc("eth_getBalance",[addr,"latest"])}
    gs = VAULT_GETTERS if name.endswith("_vault") else OTHER_GETTERS
    rec["calls"]={}
    for g in dict.fromkeys(gs):
        v=call(addr,g)
        if v: rec["calls"][g]=v
    out["addrs"][name]=rec
    print(name, rec["codesize"], flush=True)
    json.dump(out,open("results.json","w"),indent=1)
print("DONE",flush=True)
