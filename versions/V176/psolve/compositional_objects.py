"""V152: construct exact portable objects from immediate local references.

Portable identities retain the original typed JSON SHA256, not a
different Merkle digest. Tuple serialization can reuse exact child bytes;
set serialization uses the original codec/order. Bounds are explicit.
"""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import time
from . import structural_identity as I, task_population as Q, reasoning as R, compose_agenda as A

class Objects(I.Arena):
    def __init__(self,cap=32768,alias_cap=32768,wire_cap=4194304):
        super().__init__(cap)
        if type(alias_cap) is not int or alias_cap<0 or type(wire_cap) is not int or wire_cap<0:raise ValueError('invalid structural limits')
        self.alias_cap=alias_cap;self.wire_cap=wire_cap
        self._aliases={};self._canonical={};self._children=[];self._wire={};self._digest={}
        self.wire_bytes=0;self.wire_cpu_ns=0;self.digest_cpu_ns=0

    def _remember(self,value,ref):
        if type(value) in (tuple,frozenset) and self._canonical.get(id(value)) is not ref and len(self._aliases)<self.alias_cap:
            self._aliases[id(value)]=(value,ref)

    def _add(self,key,value,children):
        old=self._index.get(key)
        if old is not None:self.counts['hits']+=1;return old
        if len(self._rows)>=self.cap:
            self.counts['cutoffs']+=1;raise I.ArenaFull('structural arena cap')
        ref=I.Ref(len(self._rows));self._rows.append((ref,value));self._index[key]=ref;self._children.append(children)
        self.counts['created']+=1
        if type(value) in (tuple,frozenset):self._canonical[id(value)]=ref
        return ref

    def _intern(self,value):
        self.counts['visits']+=1;t=type(value)
        if t in (tuple,frozenset):
            known=self._canonical.get(id(value))
            if known is not None and self.resolve(known) is value:
                self.counts['object_hits']+=1;return known
            a=self._aliases.get(id(value))
            if a is not None and a[0] is value:
                self.counts['object_hits']+=1;return a[1]
            children=tuple(self._intern(x) for x in value)
            ref=self._compose(t,children);self._remember(value,ref);return ref
        if value is None:key=('none',)
        elif t in (str,int,bool):key=(t.__name__,value)
        elif t is Fraction:key=('fraction',value.numerator,value.denominator)
        else:raise TypeError('not immutable structural data: '+t.__name__)
        return self._add(key,value,())

    def _compose(self,kind,refs):
        # Validate every token before using its local slot.
        values=tuple(self.resolve(r) for r in refs)
        if kind is tuple:
            key=('tuple',tuple(r.slot for r in refs));value=values
        elif kind is frozenset:
            refs=tuple(sorted(set(refs),key=lambda r:r.slot))
            value=frozenset(values)
            if len(value)!=len(refs):raise ValueError('set collapses distinct typed values')
            key=('frozenset',tuple(r.slot for r in refs))
        else:raise ValueError('invalid structural composition')
        return self._add(key,value,refs)

    def compose(self,kind,refs):
        if type(refs) is not tuple:raise ValueError('reference sequence must be a tuple')
        start=time.process_time_ns();self.counts['compositions']+=1
        try:return self._compose(kind,refs)
        finally:self.cpu_ns+=time.process_time_ns()-start

    def children(self,ref):
        self.resolve(ref);return self._children[ref.slot]

    def _encoding(self,ref):
        self.counts['wire_visits']+=1
        old=self._wire.get(ref)
        if old is not None:self.counts['wire_hits']+=1;return old
        value=self.resolve(ref)
        if type(value) is tuple:
            result=b'["tuple",['+b','.join(self._encoding(c) for c in self.children(ref))+b']]'
        else:
            # Use the original wire for atomics and sets, including the
            # precise portable set ordering and JSON escaping convention.
            result=A.canonical(R.encode(value)).encode()
        self.counts['wire_builds']+=1
        if len(result)<=self.wire_cap-self.wire_bytes:
            self._wire[ref]=result;self.wire_bytes+=len(result)
        else:self.counts['wire_unretained']+=1
        return result

    def encoding(self,ref):
        self.resolve(ref);start=time.process_time_ns()
        try:return self._encoding(ref)
        finally:self.wire_cpu_ns+=time.process_time_ns()-start

    def identity(self,ref):
        self.resolve(ref);start=time.process_time_ns();self.counts['digest_requests']+=1
        try:
            old=self._digest.get(ref)
            if old is not None:self.counts['digest_hits']+=1;return old
            data=self.encoding(ref);self.counts['digest_bytes']+=len(data)
            value=sha256(data).hexdigest();self._digest[ref]=value;self.counts['digest_builds']+=1
            return value
        finally:self.digest_cpu_ns+=time.process_time_ns()-start

    def report(self):
        return {**super().report(),'alias_cap':self.alias_cap,'aliases':len(self._aliases),'canonical_containers':len(self._canonical),'wire_cap':self.wire_cap,'wire_bytes':self.wire_bytes,
                'wire_cpu_ns':self.wire_cpu_ns,'digest_cpu_ns':self.digest_cpu_ns,'portable_ids':len(self._digest)}
