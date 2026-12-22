import json, urllib.request, datetime, hashlib
from Crypto.Hash import keccak

RPCS = ["https://ethereum-rpc.publicnode.com","https://cloudflare-eth.com","https://eth.drpc.org","https://1rpc.io/eth"]
def post(u, body, timeout=8):
    req=urllib.request.Request(u,data=json.dumps(body).encode(),headers={'content-type':'application/json','user-agent':'curl/8'})
    return json.loads(urllib.request.urlopen(req,timeout=timeout).read())
GOOD=[]
for u in RPCS:
    try:
        d=post(u,{"jsonrpc":"2.0","id":1,"method":"eth_blockNumber","params":[]},timeout=5)
        if 'result' in d: GOOD.append(u)
    except Exception: pass
def rpc(method,params,retries=2):
    for u in GOOD[:3]:
        for _ in range(retries):
            try:
                d=post(u,{"jsonrpc":"2.0","id":1,"method":method,"params":params},timeout=10)
                if 'result' in d: return d['result']
            except Exception: pass
    return None
def sel(sig):
    k=keccak.new(digest_bits=256); k.update(sig.encode()); return "0x"+k.hexdigest()[:8]
def call(addr, sig, args=""):
    data=sel(sig)+args
    r=rpc("eth_call",[{"to":addr,"data":data},"latest"])
    return r

bhex=rpc("eth_blockNumber",[])
blk=int(bhex,16) if bhex else None
ts=None
if bhex:
    b=rpc("eth_getBlockByNumber",[bhex,False])
    if b: ts=int(b["timestamp"],16)

TARGETS={
 "fasanara":{
   "vault":"0xf6223C567F21E33e859ED7A045773526E9E3c2D5",
   "strategy":"0xC35D078092872Ec1f2ae82bcd6f0b6b89F0850de",
   "aa":"0x45054c6753b4bce40c5d54418dabc20b070f85be",
   "queue":"0x0b4F695B05902efc14344d19ED1d0B0E061C8A3E"},
 "adaptive":{
   "vault":"0x14B8E918848349D1e71e806a52c13D4e0d3246E0",
   "strategy":"0xa30bE796FB2BAbF9228359E86A041c14e29f86Fc",
   "aa":"0xae7913c672c7F1f76C2a1a0Ac4de97d082681234",
   "queue":"0x5eCF8bF9eae51c2FF47FAc8808252FaCd8e36797"},
}
VAULT_CALLS_NOARG=["isEpochRunning()","allowAAWithdrawRequest()","allowBBWithdrawRequest()","epochDuration()","instantWithdrawDelay()","expectedEpochInterest()","epochEndDate()","instantWithdrawDeadline()","lastEpochApr()","instantWithdrawAprDelta()","pendingWithdrawFees()","lastEpochInterest()","allowInstantWithdraw()","disableInstantWithdraw()","defaulted()","keyring()","keyringPolicyId()","bufferPeriod()","isDepositDuringEpochDisabled()","isInterestMinted()","isProgrammableBorrower()","isBBDepositEnabled()","managementFee()","pendingManagementFees()","openingUnclaimedFees()","unclaimedFees()","fee()","feeSplit()","feeReceiver()","owner()","paused()","lastNAVAA()","priceAA()","getContractValue()","AATranche()","BBTranche()","strategy()","token()","oneToken()","trancheAPRSplitRatio()","getCurrentAARatio()","limit()","latestHarvestBlock()"]
STRAT_CALLS=["unscaledApr()","lastApr()","getApr()","maxApr()","apr0TotalPrincipal()","epochNumber()","totalSupply()","totEpochDeposits()","pendingWithdraws()","pendingInstantWithdraws()","defaultRecoveryReserve()","defaultRecoveryPrice()","defaultRecoveryEpoch()","defaultRecoveryFinalized()","defaultInstantWithdrawsFinalized()","defaultRecoveryInitialized()","borrower()","manager()","idleCDO()","canTransfer()","underlyingToken()"]
AA_CALLS=["totalSupply()","decimals()"]

out={"block":blk,"ts":datetime.datetime.fromtimestamp(ts,datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') if ts else None,"rpc":GOOD,"targets":{}}
for name,t in TARGETS.items():
    rec={"vault":{},"strategy":{},"aa":{}}
    for s in VAULT_CALLS_NOARG:
        rec["vault"][s]=call(t["vault"],s)
    # calls with args
    aa=t["aa"]
    aapad="0"*24+aa[2:].lower()
    for s in ["getApr(address)","virtualPrice(address)","tranchePrice(address)","balanceOf(address)"]:
        rec["vault"][s]=call(t["vault"],s,aapad)
    for s in ["tranchePrice(address)","virtualPrice(address)"]:
        rec["vault"]["BB_"+s]=call(t["vault"],s,"0"*24+t["strategy"][2:].lower()) if False else None
    for s in STRAT_CALLS:
        rec["strategy"][s]=call(t["strategy"],s)
    rec["strategy"]["balanceOf(vault)"]=call(t["strategy"],"balanceOf(address)","0"*24+t["vault"][2:].lower())
    for s in AA_CALLS:
        rec["aa"][s]=call(aa,s)
    rec["aa"]["balanceOf(vault)"]=call(aa,"balanceOf(address)","0"*24+t["vault"][2:].lower())
    rec["aa"]["balanceOf(strategy)"]=call(aa,"balanceOf(address)","0"*24+t["strategy"][2:].lower())
    rec["vault_u64"]=rec["vault"]
    out["targets"][name]=rec
    print("done",name,flush=True)
json.dump(out,open("results_w1.json","w"),indent=1)
print("DONE_W1",flush=True)
