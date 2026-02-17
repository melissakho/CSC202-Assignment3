from typing import Optional, Union, TypeAlias, cast
from dataclasses import dataclass
import unittest
import sys
sys.setrecursionlimit(10**6)

# returns number of times ASCII character w code i appears 
def cnt_freq(text: str) -> list[int]:
    freqs: list[int] = [0] * 256
    for ch in text:
        code = ord(ch)
        if 0 <= code <= 255:
            freqs[code] += 1
    return freqs

HTree = Union["HLeaf", "HNode"]

@dataclass(frozen=True)
class HLeaf:
    count: int
    char: str

@dataclass(frozen=True)
class HNode:
    count: int
    char: str
    left: HTree
    right: HTree

HTList : TypeAlias = Union[None, "HTLNode"]

@dataclass(frozen=True)
class HTLNode:
    first: HTree
    rest: HTList

# returns whether t1 should come before t2
def tree_lt(t1: HTree, t2: HTree) -> bool:
    if t1.count < t2.count:
        return True
    elif t1.count > t2.count:
        return False
    else:
        return t1.char < t2.char

#return length of HTList
def list_len(lst: HTList) -> int:
    if lst is None:
        return 0
    else:
        return 1 + list_len(lst.rest)

#return the HTree at the index given
def list_ref(lst: HTList, idx: int) -> HTree:
    if idx < 0:
        raise ValueError("negative index")
    if lst is None:
        raise ValueError("index out of range")
    if idx == 0:
        return lst.first
    return list_ref(lst.rest, idx - 1)

#return HTList containing 256 HTLeafs
def base_tree_list(freqs: list[int]) -> HTList:
    if len(freqs) != 256:
        raise ValueError("freq array must have length 256")
    lst: HTList = None
    for i in range(255, -1, -1):
        lst = HTLNode(HLeaf(freqs[i], chr(i)), lst)
    return lst

#insert a tree and return the new sorted list
def tree_list_insert(sorted_lst: HTList, t: HTree) -> HTList:
    if sorted_lst is None:
        return HTLNode(t, None)
    if tree_lt(t, sorted_lst.first):
        return HTLNode(t, sorted_lst)
    return HTLNode(sorted_lst.first, tree_list_insert(sorted_lst.rest, t))

#sort HTList using empty lists
def initial_tree_sort(unsorted_lst: HTList) -> HTList:
    def helper(remaining: HTList, acc_sorted: HTList) -> HTList:
        if remaining is None:
            return acc_sorted
        else:
            return helper(remaining.rest, tree_list_insert(acc_sorted, remaining.first))
    return helper(unsorted_lst, None)


def coalesce_once(sorted_lst: HTList) -> HTList:
    if sorted_lst is None or sorted_lst.rest is None:
        raise ValueError("coalesce_once requires list length of 2 or more")
    a: HTree = sorted_lst.first
    b: HTree = sorted_lst.rest.first
    remaining: HTList = sorted_lst.rest.rest
    new_char = a.char if a.char < b.char else b.char
    new_node: HTree = HNode(a.count + b.count, new_char, a, b)
    return tree_list_insert(remaining, new_node)


def coalesce_all(sorted_lst: HTList) -> HTree:
    if sorted_lst is None:
        raise ValueError("coalesce_all requires list length of 1 or more")
    if sorted_lst.rest is None:
        return sorted_lst.first
    return coalesce_all(coalesce_once(sorted_lst))


# make Huffman tree from string
def string_to_HTree(s: str) -> HTree:
    freqs = cnt_freq(s)
    treelist = base_tree_list(freqs)
    sorted_treelist = initial_tree_sort(treelist)
    return coalesce_all(sorted_treelist)


def build_encoder_array(t: HTree) -> list[str]:
    enc: list[str] = [""] * 256
    def walk(tree: HTree, path: str) -> None:
        if isinstance(tree, HLeaf):
            enc[ord(tree.char)] = path
        else:
            walk(tree.left, path + "0")
            walk(tree.right, path + "1")
    walk(t, "")
    return enc

def encode_string_one(s: str, encoder: list[str]) -> str:
    out_bits: list[str] = []
    for ch in s:
        code = ord(ch)
        if 0 <= code <= 255:
            out_bits.append(encoder[code])
    return "".join(out_bits)

def bits_to_bytes(bits: str) -> bytearray:
    if len(bits) == 0:
        return bytearray(0)
    remainder = len(bits) % 8
    if remainder != 0:
        bits = bits + ("0" * (8 - remainder))
    nbytes = len(bits) // 8
    b = bytearray(nbytes)
    for i in range(nbytes):
        chunk = bits[i * 8:(i + 1) * 8]
        b[i] = int(chunk, 2)
    return b

def huffman_code_file(source_path: str, target_path: str) -> None:
    with open(source_path, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()
    tree = string_to_HTree(text)
    encoder = build_encoder_array(tree)
    bits = encode_string_one(text, encoder)
    data = bits_to_bytes(bits)
    with open(target_path, "wb") as out:
        out.write(data)

class Tests(unittest.TestCase):
    def test_cnt_freq_empty(self):
        freqs = cnt_freq("")
        self.assertEqual(len(freqs), 256)
        self.assertTrue(all(x == 0 for x in freqs))

    def test_cnt_freq_basic(self):
        freqs = cnt_freq("AaA")
        self.assertEqual(freqs[ord("A")], 2)
        self.assertEqual(freqs[ord("a")], 1)

    def test_tree_lt(self):
        t1: HTree = HLeaf(1, "b")
        t2: HTree = HLeaf(2, "a")
        t3: HTree = HLeaf(1, "c")
        self.assertTrue(tree_lt(t1, t2))
        self.assertTrue(tree_lt(t1, t3))
        self.assertFalse(tree_lt(t3, t1))

    def test_list_len_and_ref(self):
        a: HTree = HLeaf(1, "a")
        b: HTree = HLeaf(2, "b")
        lst: HTList = HTLNode(a, HTLNode(b, None))
        self.assertEqual(list_len(lst), 2)
        self.assertEqual(list_ref(lst, 0), a)
        self.assertEqual(list_ref(lst, 1), b)
        with self.assertRaises(ValueError):
            list_ref(lst, 2)

    def test_base_tree_list(self):
        freqs = [0] * 256
        freqs[65] = 7  # 'A'
        lst = base_tree_list(freqs)
        self.assertEqual(list_len(lst), 256)
        first = list_ref(lst, 0)
        mid = list_ref(lst, 65)
        last = list_ref(lst, 255)
        self.assertIsInstance(first, HLeaf)
        self.assertEqual(cast(HLeaf, first).char, chr(0))
        self.assertEqual(cast(HLeaf, mid).char, "A")
        self.assertEqual(cast(HLeaf, mid).count, 7)
        self.assertEqual(cast(HLeaf, last).char, chr(255))

    def test_tree_list_insert(self):
        a: HTree = HLeaf(1, "b")
        b: HTree = HLeaf(2, "a")
        c: HTree = HLeaf(1, "a")
        sorted_lst: HTList = HTLNode(a, HTLNode(b, None))
        out = tree_list_insert(sorted_lst, c)
        self.assertEqual(list_ref(out, 0), c)
        self.assertEqual(list_ref(out, 1), a)
        self.assertEqual(list_ref(out, 2), b)

    def test_initial_tree_sort(self):
        a: HTree = HLeaf(2, "b")
        b: HTree = HLeaf(1, "c")
        c: HTree = HLeaf(1, "a")
        unsorted_lst: HTList = HTLNode(a, HTLNode(b, HTLNode(c, None)))
        sorted_lst = initial_tree_sort(unsorted_lst)
        self.assertEqual(list_ref(sorted_lst, 0), c)
        self.assertEqual(list_ref(sorted_lst, 1), b)
        self.assertEqual(list_ref(sorted_lst, 2), a)

    def test_build_encoder_array_simple(self):
        t: HTree = HNode(3, "a", HLeaf(1, "a"), HLeaf(2, "b"))
        enc = build_encoder_array(t)
        self.assertEqual(enc[ord("a")], "0")
        self.assertEqual(enc[ord("b")], "1")

    def test_encode_string_one(self):
        t: HTree = HNode(3, "a", HLeaf(1, "a"), HLeaf(2, "b"))
        enc = build_encoder_array(t)
        self.assertEqual(encode_string_one("ab", enc), "01")
        self.assertEqual(encode_string_one("", enc), "")

    def test_bits_to_bytes(self):
        self.assertEqual(bits_to_bytes("10101111"), bytearray([175]))
        self.assertEqual(bits_to_bytes("1"), bytearray([128]))
        self.assertEqual(bits_to_bytes(""), bytearray(0))

if (__name__ == '__main__'):
    unittest.main()
