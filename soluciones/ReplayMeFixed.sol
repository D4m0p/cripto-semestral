// SPDX-License-Identifier: AGPL-3.0-or-later
pragma solidity ^0.8.9;

contract ReplayMeFixed {
  string private flag;
  mapping(address => uint) public balances;
  mapping(address => uint) public nonces;
  uint public blockNumber;

  constructor(string memory _flag){
    flag = _flag;
  }

  function _digest(string memory action, address account) internal view returns (bytes32) {
    bytes32 h = keccak256(abi.encodePacked(address(this), block.chainid, action, account, nonces[account]));
    return keccak256(abi.encodePacked("\x19Ethereum Signed Message:\n32", h));
  }

  function _verify(string memory action, address account, uint8 v, bytes32 r, bytes32 s) internal view {
    address signer = ecrecover(_digest(action, account), v, r, s);
    require(signer != address(0) && signer == account, "Not a valid signature");
  }

  function deposit(address account, uint8 v, bytes32 r, bytes32 s) public payable {
    _verify("DEPOSIT", account, v, r, s);
    nonces[account]++;
    balances[account] += msg.value;
    blockNumber = block.number;
  }

  function extractFunds(address account, uint8 v, bytes32 r, bytes32 s) public {
    require(msg.sender == account, "Only the signer can extract");
    _verify("EXTRACT", account, v, r, s);
    nonces[account]++;
    uint amount = balances[account];
    balances[account] = 0;
    payable(account).transfer(amount);
  }

  function getFlag() public view returns (string memory) {
    require(address(this).balance == 0, "Contract not exploited");
    return flag;
  }
}