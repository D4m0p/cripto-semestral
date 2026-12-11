# Evidencia de los retos del grupo

Entorno local: Ganache (cadena 1337) y aplicación Level Up. Jugador de prueba `0x9400f8e959374b73c710C7FafB2e55A19b3C5fAc`. Se documentan los tres retos del grupo: 9 y 10 (integrante 2) y 12 (integrante 1). Cada uno se desplegó desde la aplicación, se resolvió con transacciones del jugador y se validó con `validateFlag` en el contrato base.

| Nivel | Reto | Puntos | Contrato | Validado |
|---|---|---|---|---|
| 9 | Rich_Club | 250 | `0xBcc9bFa0fe3b2445644530a6Eb1481DCB97bFfE8` | Sí |
| 10 | Deny_To_Me | 200 | `0x7e1C8B417C6A2386Db80474466D9F0C76E786048` | Sí |
| 12 | Replay_Me | 250 | `0x9Db7414734A6CBA021685D5a4E8629514E168E03` | Sí |

**Total de puntos:** 700.

## Nivel 9: Rich_Club (250 puntos)

**Tipo de fallo:** Préstamo relámpago (flash loan)

`getFlag()` solo mira el saldo del token en ese instante. Un contrato pide un `flashLoan` de 2 tokens, llama a `getFlag()` dentro de `executeOperation` y devuelve el préstamo en la misma transacción.

- Contrato del reto: `0xBcc9bFa0fe3b2445644530a6Eb1481DCB97bFfE8`
- Flag obtenida: `236129714664011749584082135376076868255`

| # | Transacción | Hash | Bloque | Gas | Estado |
|---|---|---|---|---|---|
| 1 | despliegue de contrato | `0x898a424f7f8a8109f199a3f05accc91b51dc13cfc020d7e6bc9e44106f0df955` | 154 | 699746 | OK |
| 2 | start(2000000000000000000) | `0x3c11af10e082846f56ee15151db4c2d18bdc2397d3828eb729a455e577626725` | 155 | 149721 | OK |
| 3 | validateFlag(contrato, flag) | `0xe3efc1e5c86271636f38055a230ba31153807f9d83eea913808702dbb4d85100` | 156 | 58856 | OK |

Validación en el contrato base (`checkFlag`): **True**

## Nivel 10: Deny_To_Me (200 puntos)

**Tipo de fallo:** Denegación de servicio por receptor que revierte

`getFlag()` exige que algún pago con `send` falle. Un contrato listado como ganador, cuyo `receive()` siempre revierte, cumple la condición y obtiene la flag.

- Contrato del reto: `0x7e1C8B417C6A2386Db80474466D9F0C76E786048`
- Flag obtenida: `99899102136749379755115977851404361529`
- Observación: minimunFee = 3

| # | Transacción | Hash | Bloque | Gas | Estado |
|---|---|---|---|---|---|
| 1 | despliegue de contrato | `0x2875cf9ab5ad2a1026ac2a59e0e2820640e37da08de244a93aa662b839496efd` | 159 | 618434 | OK |
| 2 | go(0x7e1C8B417C6A2386Db80474466D9F0C76E7860, 1) | `0xc1ce0fa446c830b1b97c4e5e0f26c944859e5394caa5a54a2506aad5fd0038cb` | 160 | 180736 | OK |
| 3 | validateFlag(contrato, flag) | `0x339c698c769629c069e970c19f060da36f927d68404b89308cc76eeb6eccd3c2` | 161 | 58844 | OK |

Validación en el contrato base (`checkFlag`): **True**

## Nivel 12: Replay_Me (250 puntos)

**Tipo de fallo:** Reutilización de firma (replay)

El depósito del servidor deja en la cadena `(hash, v, r, s)`. Nada impide reutilizar esa firma en `extractFunds`: vacía el saldo del contrato y habilita `getFlag()`.

- Contrato del reto: `0x2749dDA95Fc561f07A497C73aD0fcDB21B8d549d`
- Flag obtenida: `122798443074296274606124166757510614868`
- Observación: firma reutilizada del depósito del bloque 19

| # | Transacción | Hash | Bloque | Gas | Estado |
|---|---|---|---|---|---|
| 1 | extractFunds(firma del depósito) | `0x3e14dd52d470d205bb4e1be3334035c763dcb1ccef08ee2f0f580033472e70e4` | 21 | 37312 | OK |
| 2 | validateFlag(contrato, flag) | `0x0088dfcdd155580b3f2785a461525ffbf73d581d7cbd24f90bdb0ce82c941aab` | 22 | 58856 | OK |

Validación en el contrato base (`checkFlag`): **True**

Corrección: `soluciones/ReplayMeFixed.sol` (firma ligada a acción, contrato, chain id, cuenta y nonce). Prueba en Ganache: `soluciones/prueba_replaymefixed.py`; el ataque revierte y el uso legítimo funciona.

## Capturas

- `capturas/04_aviso_jugador_registrado.jpg`: aviso de la página de registro cuando la cuenta ya es jugador.
- `capturas/05_portada_tema_noche.jpg` y `capturas/06_portada_tema_dia.jpg`: portada rediseñada en los dos temas, con los tres retos del grupo.
- `capturas/07_reto12_firma_deposito.png`, `capturas/08_reto12_ataque_flag.png` y `capturas/09_reto12_correccion_ganache.png`: salida de terminal del Reto 12 (ataque y corrección).
