"""V152: exact task identities and live reference-backed projections.

The base dispatcher still controls readiness, emission depth, admission
transactions, dependency completion, result evidence and proof checks.
Local refs are representation only; actual symbolic tasks consume normal
portable tuples, not local tokens.
"""
from collections import Counter
from dataclasses import dataclass
import time
from . import task_population as Q, reasoning as R, compositional_objects as C, structural_identity as I, task_capabilities as K

@dataclass(frozen=True)
class DescriptorTemplate:
    owner:object
    fields:tuple

class ReferencePopulation(Q.Population):
    def __init__(self,handlers,max_objects=64,max_depth=2,max_steps=512,object_cap=32768,alias_cap=32768,wire_cap=4194304,share_rows=True,cache_validation=True):
        super().__init__(handlers,max_objects,max_depth,max_steps)
        self.objects=C.Objects(object_cap,alias_cap,wire_cap)
        self.share_rows=share_rows;self.cache_validation=cache_validation
        self._validated={};self._live_rows={};self.counts=Counter();self.times=Counter()

    def ref(self,value):
        try:return self.objects.intern(value)
        except (I.ArenaFull,TypeError):
            self.counts['portable_fallback']+=1;return None

    def prepare_descriptor(self,d):
        ref=self.ref(d)
        return d if ref is None else self.objects.resolve(ref)

    def identity(self,d):
        start=time.process_time_ns()
        try:
            ref=self.ref(d)
            return Q.digest(d) if ref is None else self.objects.identity(ref)
        finally:self.times['identity_ns']+=time.process_time_ns()-start

    def same_descriptor(self,a,b):
        if a is b:return True
        ar,br=self.ref(a),self.ref(b)
        if ar is not None and br is not None:return ar is br
        return R.same(a,b)

    def _validate(self,d,available):
        start=time.process_time_ns()
        try:
            ref=self.ref(d)
            if self.cache_validation and ref is not None and ref in self._validated:
                # Static fields already checked on this exact immutable
                # descriptor. Dynamic limits/deps/capability are checked
                # on every admission; old record status is not cached.
                if d[Q.KIND] not in self.handlers:raise ValueError('bad task descriptor/capability')
                if not 0<=d[Q.DEPTH]<=self.max_depth:raise ValueError('depth cap')
                if any(k not in available for k in d[Q.DEPS]):raise ValueError('missing dependency')
                self.counts['static_validation_hits']+=1
                return self._validated[ref]
            out=super()._validate(d,available);self.counts['static_validations']+=1
            if self.cache_validation and ref is not None:self._validated[ref]=out
            return out
        finally:self.times['validation_ns']+=time.process_time_ns()-start

    def template(self,kind,goal=None,options=(),deps=(),locks=(),depth=0):
        d=Q.descriptor(kind,goal,options=options,deps=deps,locks=locks,depth=depth)
        fields=tuple(self.ref(x) for x in d)
        if any(x is None for x in fields):return None
        self.counts['templates']+=1
        return DescriptorTemplate(self.objects,fields)

    def bind(self,template,env=()):
        if type(template) is not DescriptorTemplate or template.owner is not self.objects or len(template.fields)!=7:raise ValueError('foreign descriptor template')
        base=tuple(self.objects.resolve(x) for x in template.fields)
        e=tuple(sorted(dict(env).items()))
        ref=self.ref(e);self.counts['template_bindings']+=1
        if ref is not None:
            fields=template.fields[:Q.ENV]+(ref,)+template.fields[Q.ENV+1:]
            try:return self.objects.resolve(self.objects.compose(tuple,fields))
            except I.ArenaFull:pass
        return base[:Q.ENV]+(e,)+base[Q.ENV+1:]

    def submit_ref(self,ref):
        return self.submit(self.objects.resolve(ref))

    def _row(self,i):
        r=self.records[i];state=(r.status,r.spent,r.last,r.order)
        old=self._live_rows.get(i)
        if old is not None and r.spec is old[0] and r.public is old[1] and state==old[2] and all(type(x) is type(y) for x,y in zip(state,old[2])):
            self.counts['row_hits']+=1;return old[3],old[4]
        value=(i,r.spec,*state,r.public)
        if not self.share_rows:return value,None
        self.counts['row_builds']+=1
        refs=tuple(self.ref(x) for x in value)
        if any(x is None for x in refs):
            self._live_rows.pop(i,None);return value,None
        try:ref=self.objects.compose(tuple,refs)
        except I.ArenaFull:
            self._live_rows.pop(i,None);return value,None
        row=self.objects.resolve(ref)
        self._live_rows[i]=(r.spec,r.public,state,row,ref)
        return row,ref

    def snapshot(self):
        start=time.process_time_ns();self.counts['snapshots']+=1
        try:
            if not self.share_rows:return super().snapshot()
            return tuple(self._row(i)[0] for i in self.records)
        finally:self.times['snapshot_ns']+=time.process_time_ns()-start

    def project(self,ids):
        start=time.process_time_ns();self.counts['projections']+=1
        try:
            if not self.share_rows:return super().project(ids)
            rows=tuple(self._row(i) for i in ids)
            if all(r[1] is not None for r in rows):
                try:
                    ref=self.objects.compose(tuple,tuple(r[1] for r in rows));self.counts['composed_relations']+=1
                    return self.objects.resolve(ref)
                except I.ArenaFull:pass
            return tuple(r[0] for r in rows)
        finally:self.times['projection_ns']+=time.process_time_ns()-start

    def report(self):
        return dict(counts=dict(self.counts),times_ns=dict(self.times),objects=self.objects.report(),
                    cached_validations=len(self._validated),cached_rows=len(self._live_rows),share_rows=self.share_rows,cache_validation=self.cache_validation)

class ReferenceCapabilities(K.Capabilities):
    def request_identity(self,d):return self.pop.identity(d)

def runtime(limits,library,**kw):
    c=ReferenceCapabilities(limits,library)
    p=ReferencePopulation(c.handlers(),limits['max_objects'],limits['max_depth'],limits['max_steps'],**kw);c.pop=p
    return p
