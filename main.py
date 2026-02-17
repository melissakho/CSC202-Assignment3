from typing import Optional, Union
from dataclasses import dataclass
import unittest
import sys
sys.setrecursionlimit(10**6)

# returns number of times ASCII character w code i appears 
def cnt_freq(text: str) -> List(int):
    freq = []
    for i in range(256):
        freq.append(0)
    
    for ch in text:
        code = ord(ch)
        if code >= 0 and code <=255:
            freq[code] += 1
    
    return freq

HTree = Union["HLeaf", "HNode"]

@dataclass(frozen=True)
class HLeaf:
    count: int
    char: str
    left: HTree
    right: HTree

class HNode:
    count: int
    char: str

class HTLNode: 
    first: HTree
    rest: Optional["HTLNode"]

HTList = Optional[HTLNode]

# returns whether t1 should come before t2
def tree_lt(t1: HTree, t2: HTree) -> bool:
    if t1.count < t2.count:
        return True
    elif t1.count > t2.count:
        return False
    else:
        return t1.char < t2.char

#
def list_len(lst: HTList) -> int:
    match lst:
        case None:
            return 0
        case HTLNode(first, rest):
            return 1 + list_len
class Tests(unittest.TestCase):
    pass

if (__name__ == '__main__'):
    unittest.main()
