import json, time, urllib.request, sys
from Crypto.Hash import keccak

RPCS = ["https://ethereum-rpc.publicnode.com","https://eth.llamarpc.com","https://cloudflare-eth.com","https://eth.drpc.org","https://1rpc.io/eth","https://rpc.ankr.com/eth"]
def keccak_hex(s):
    k=keccak.new(digest_bits=256); k.update(s.encode()); return k.hexdigest()
def sel(sig): return '0x'+keccak_hex(sig)[:8]
def rpc(method,params,cache={}):
    body=json.dumps({"jsonrpc":"2.0","id":1,"method":method,"params":params}).encode()
    for r in range(3):
        for u in RPCS:
            try:
                req=urllib.request.Request(u,data=body,headers={'content-type':'application/json','user-agent':'curl/8'})
                d=json.loads(urllib.request.urlopen(req,timeout=15).read())
                if 'result' in d: cache['url']=u; return d['result']
            except Exception as e:
                err=str(e); continue
        time.sleep(1)
    return None
VAULTS = {
 "fasanara_vault":"0xf6223C567F21E33e859ED7A045773526E9E3c2D5",
 "fasanara_strategy":"0xC35D078092872Ec1f2ae82bcd6f0b6b89F0850de",
 "fasanara_lp":"0x45054c6753b4bce40c5d54418dabc20b070f85be",
 "fasanara_queue":"0x0b4F695B05902efc14344d19ED1d0B0E061C8A3E",
 "adaptive_vault":"0x14B8E918848349D1e71e806a52c13D4e0d3246E0",
 "adaptive_strategy":"0xa30bE796FB2BAbF9228359E86A041c14e29f86Fc",
 "adaptive_lp":"0xae7913c672c7F1f76C2a1a0Ac4de97d082681234",
 "adaptive_queue":"0x5eCF8bF9eae51c2FF47FAc8808252FaCd8e36797",
 "falconx_vault":"0x433D5B175148dA32Ffe1e1A37a939E1b7e79be4d",
 "falconx_strategy":"0x17E9Ab2992dfecBe779a06A92a6cDB9fE6aEeEf3",
 "falconx_lp":"0xC26A6Fa2C37b38E549a4a1807543801Db684f99C",
 "falconx_queue":"0x5cC24f44cCAa80DD2c079156753fc1e908F495DC",
 "rockawayx_vault":"0x9cF358aff79DeA96070A85F00c0AC79569970Ec3",
 "rockawayx_strategy":"0x3Fc0265E92EeafED0cCd9F8621764Ce0981882cE",
 "rockawayx_lp":"0xEC6a70F62a83418c7fb238182eD2865F80491a8B",
 "rockawayx_queue":"0xBC6cffAFC8F98d7DF780cE05fA55e14781C1C14D",
 "m1_vault":"0x7A4E728B9fEbec04de724821eb9056828C2D1c06",
 "m1_strategy":"0xf6b24eC487680Aa3716f0DAEfB9264419b429384",
 "m1_lp":"0x9372a533Db980bD9591D3c7C457dC220Bf1A0Ab4",
 "twoprime_vault":"0x338e0a8008364a4d5139cB49E00e93bDb51290d6",
 "twoprime_strategy":"0x74E862277B5BEC233E2f1b0272CE1e215462507a",
 "twoprime_lp":"0xD1624bb76743dd8dC8D8043246e7338A5CD23772",
 "twoprime_queue":"0x2Cd361544a3647Ab16A983cA2576f084abEA80D0",
}
GETTERS = ["token()","strategy()","strategyToken()","AATranche()","BBTranche()","priceAA()","priceBB()","lastNAVAA()","lastNAVBB()","isBBDepositEnabled()","paused()","owner()","guardian()","oneToken()","trancheAPRSplitRatio()","fee()","managementFee()","getContractValue()","pendingManagementFees()","unclaimedFees()","latestHarvestBlock()","queue()","epochQueue()","writeOff()","orchestrator()","keyringWhitelist()","programmableBorrower()","totalSupply()","decimals()","symbol()","name()","borrower()","epochNumber()","cdo()","CDO()","limit()","minAprSplitAYS()","isAYSActive()","skipDefaultCheck()","getCurrentAARatio()","strategyTokenPrice()","price()","getPrice()"]
BLOCK_TAG="latest"
out={"block": rpc("eth_blockNumber",[]), "rpc_url": None, "addrs":{}}
IMPL_SLOT="0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"
ADMIN_SLOT="0xb53127684a568b3173ae13b9f8a6016e0192bbe5a54a33f68b2b2e7cf2a5a5a4"
ADMIN_SLOT="0xb53127684a568b3173ae13b9f8a6016e0192bbe5a54a33f68b2b2e7cf2a5b5a"  # placeholder fixed below
ADMIN_SLOT="0xb53127684a568b3173ae13b9f8a6016e0192bbe5a54a33f68b2b2e7cf2a5b6a5b" 
ADMIN_SLOT="0xb53127684a568b3173ae13b9f8a6016e0192bbe5a54a33f68b2b2e7cf2a5b240"
# correct EIP-1967 admin slot computed from keccak("eip1967.proxy.admin")-1 at runtime
ADMIN_SLOT='0x'+format((int(keccak_hex("eip1967.proxy.admin"),16)-1)%(1<<256),'064x')
IMPL_SLOT='0x'+format((int(keccak_hex("eip1967.proxy.implementation"),16)-1)%(1<<256),'064x')
out["slots"]={"impl":IMPL_SLOT,"admin":ADMIN_SLOT}
for name,addr in VAULTS.items():
    rec={}
    code=rpc("eth_getCode",[addr,"latest"])
    rec["codesize"]= (len(code)-2)//2 if code else None
    rec["impl"]= rpc("eth_getStorageAt",[addr,IMPL_SLOT,"latest"])
    rec["admin"]= rpc("eth_getStorageAt",[addr,ADMIN_SLOT,"latest"])
    rec["eth_balance"]= rpc("eth_getBalance",[addr,"latest"])
    calls={}
    for g in GETTERS:
        res=rpc("eth_call",[{"to":addr,"data":sel(g)},"latest"])
        if res and res!='0x': calls[g]=res
    rec["calls"]=calls
    out["addrs"][name]={"addr":addr,**rec}
    print(name, rec["codesize"], rec["impl"], rec["admin"], flush=True)
out["rpc_url"]=rpc.__defaults__[0].get('url') if rpc.__defaults__ else None
json.dump(out,open("results.json","w"),indent=1)
print("DONE")
