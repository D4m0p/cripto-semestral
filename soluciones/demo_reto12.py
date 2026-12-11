import sys; sys.path.insert(0,'/tmp')
import solve as S
from web3 import Web3
w3=S.w3
c=S.deploy_level(12)
print('$ contrato ReplayMe desplegado por la plataforma:',c.address)
print('$ saldo del contrato (wei):',w3.eth.getBalance(c.address))
try: c.functions.getFlag().call({'from':S.me})
except Exception as e: print('$ getFlag() ->',str(e).split('revert')[-1].strip(" :'\")") or 'revert')
bn=c.functions.blockNumber().call()
print('$ blockNumber() ->',bn)
sel=bytes(S.sel('deposit(bytes32,uint8,bytes32,bytes32)'))
for t in w3.eth.getBlock(bn,True).transactions:
    if t['to'] and t['to'].lower()==c.address.lower() and Web3.toBytes(hexstr=t['input'])[:4]==sel:
        a=c.decode_function_input(t['input'])[1]
        print('$ transaccion deposit en el bloque',bn,':',t['hash'].hex())
        print('    _hashedMessage =',a['_hashedMessage'].hex())
        print('    _v             =',a['_v'])
        print('    _r             =',a['_r'].hex())
        print('    _s             =',a['_s'].hex())
        print('    saldo depositado:',t['value'],'wei')
        print('    firmante recuperado:',c.functions._verifyMessage(a['_hashedMessage'],a['_v'],a['_r'],a['_s']).call())
        r=S.send(c.functions.extractFunds(a['_hashedMessage'],a['_v'],a['_r'],a['_s']))
        print('$ extractFunds(misma firma) desde el jugador',S.me)
        print('    tx',S.TXLOG[-1]['hash'],'bloque',r.blockNumber,'gas',r.gasUsed,'estado OK')
        break
print('$ saldo del contrato (wei):',w3.eth.getBalance(c.address))
flag=c.functions.getFlag().call({'from':S.me})
print('$ getFlag() ->',flag)
S.send(S.base.functions.validateFlag(c.address,flag),label='validateFlag')
print('$ validateFlag(contrato, flag): tx',S.TXLOG[-1]['hash'],'bloque',S.TXLOG[-1]['block'])
print('$ checkFlag(contrato, jugador) ->',S.base.functions.checkFlag(c.address,S.me).call())
