import json
from web3 import Web3
from eth_account import Account
from eth_account.messages import encode_defunct
w3=Web3(Web3.HTTPProvider('http://chain1:8545'))
O=json.load(open('/tmp/out.json'))['ReplayMeFixed']
player=Account.from_key(open('/tmp/player.key').read().strip())
plat=Account.create()
fund=w3.eth.accounts[0]
w3.eth.send_transaction({'from':fund,'to':plat.address,'value':10**19})
def send(acct,fn,value=0):
    tx=fn.buildTransaction({'chainId':1337,'from':acct.address,'nonce':w3.eth.getTransactionCount(acct.address),'gas':1_000_000,'gasPrice':2*10**9,'value':value})
    h=w3.eth.sendRawTransaction(acct.sign_transaction(tx).rawTransaction); r=w3.eth.waitForTransactionReceipt(h); return r
def intento(nombre,acct,fn,value=0):
    try:
        fn.call({'from':acct.address,'value':value}); r=send(acct,fn,value); print('  %-62s -> OK (bloque %d)'%(nombre,r.blockNumber))
    except Exception as e:
        m=str(e); m=m.split('revert')[-1].strip(' :\'")') if 'revert' in m else m[:80]
        print('  %-62s -> REVIERTE: %s'%(nombre,m))
c=w3.eth.contract(abi=O['abi'],bytecode=O['bin'])
tx=c.constructor('FLAG{prueba}').buildTransaction({'chainId':1337,'from':player.address,'nonce':w3.eth.getTransactionCount(player.address),'gas':3_000_000,'gasPrice':2*10**9})
r=w3.eth.waitForTransactionReceipt(w3.eth.sendRawTransaction(player.sign_transaction(tx).rawTransaction))
k=w3.eth.contract(address=r.contractAddress,abi=O['abi']); print('ReplayMeFixed desplegado en',k.address,'(bloque %d)'%r.blockNumber)
def firma(action,account,signer):
    n=k.functions.nonces(account).call()
    h=Web3.solidityKeccak(['address','uint256','string','address','uint256'],[k.address,1337,action,account,n])
    s=signer.sign_message(encode_defunct(h)); return s.v,Web3.toBytes(s.r).rjust(32,b'\0'),Web3.toBytes(s.s).rjust(32,b'\0')
print('1) La plataforma deposita con su firma (nonce 0)')
v,rr,ss=firma('DEPOSIT',plat.address,plat)
intento('deposit(plataforma, firma DEPOSIT)',plat,k.functions.deposit(plat.address,v,rr,ss),10**18)
print('   saldo del contrato: %s wei | nonce de la plataforma: %d'%(w3.eth.getBalance(k.address),k.functions.nonces(plat.address).call()))
print('2) Ataque del Reto 12: reutilizar la firma del deposito')
intento('extractFunds(plataforma, firma del deposito) desde el jugador',player,k.functions.extractFunds(plat.address,v,rr,ss))
intento('extractFunds(plataforma, firma del deposito) desde la plataforma',plat,k.functions.extractFunds(plat.address,v,rr,ss))
intento('deposit(plataforma, misma firma) otra vez',plat,k.functions.deposit(plat.address,v,rr,ss),10**18)
intento('extractFunds(jugador, firma del deposito) con cuenta del jugador',player,k.functions.extractFunds(player.address,v,rr,ss))
intento('getFlag() con el contrato aun con fondos',player,k.functions.getFlag())
print('   saldo del contrato tras los intentos: %s wei'%w3.eth.getBalance(k.address))
print('3) Uso legitimo: la plataforma firma EXTRACT (nonce nuevo) y retira')
v2,r2,s2=firma('EXTRACT',plat.address,plat)
intento('extractFunds(plataforma, firma EXTRACT) desde la plataforma',plat,k.functions.extractFunds(plat.address,v2,r2,s2))
print('   saldo del contrato: %s wei | nonce: %d'%(w3.eth.getBalance(k.address),k.functions.nonces(plat.address).call()))
intento('extractFunds con la firma EXTRACT ya usada',plat,k.functions.extractFunds(plat.address,v2,r2,s2))
print('   getFlag() ahora ->',k.functions.getFlag().call())
