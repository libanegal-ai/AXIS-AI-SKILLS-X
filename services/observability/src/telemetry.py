"""Dependency-free AXIS execution telemetry primitives."""
from __future__ import annotations
import re, threading
from collections import defaultdict
from dataclasses import dataclass
from typing import Mapping
_NAME=re.compile(r"^[a-zA-Z_:][a-zA-Z0-9_:]*$")
_ALLOWED_LABELS={"service","environment","operation","outcome","reason"}
@dataclass(frozen=True)
class TraceContext:
 trace_id:str
 span_id:str
 sampled:bool=False
 def __post_init__(self):
  if not re.fullmatch(r"[0-9a-f]{32}",self.trace_id) or self.trace_id=="0"*32: raise ValueError("invalid trace id")
  if not re.fullmatch(r"[0-9a-f]{16}",self.span_id) or self.span_id=="0"*16: raise ValueError("invalid span id")
 def traceparent(self): return f"00-{self.trace_id}-{self.span_id}-{'01' if self.sampled else '00'}"
 @classmethod
 def parse(cls,value):
  parts=value.split("-") if isinstance(value,str) else []
  if len(parts)!=4 or parts[0]!="00" or parts[3] not in {"00","01"}: raise ValueError("invalid traceparent")
  return cls(parts[1],parts[2],parts[3]=="01")
class MetricsRegistry:
 def __init__(self): self._lock=threading.Lock(); self._counters=defaultdict(float); self._observations=defaultdict(list)
 def _key(self,name,labels):
  if not _NAME.fullmatch(name): raise ValueError("invalid metric name")
  if set(labels)-_ALLOWED_LABELS: raise ValueError("high-cardinality or unsupported metric label")
  pairs=tuple(sorted((str(k),str(v)) for k,v in labels.items()))
  if any(len(v)>48 or not re.fullmatch(r"[A-Za-z0-9_.:-]*",v) for _,v in pairs): raise ValueError("invalid label value")
  return name,pairs
 def inc(self,name,*,labels=None,value=1.0):
  if value<=0: raise ValueError("counter increment must be positive")
  key=self._key(name,labels or {})
  with self._lock: self._counters[key]+=value
 def observe(self,name,value,*,labels=None):
  if value<0: raise ValueError("observation must be non-negative")
  key=self._key(name,labels or {})
  with self._lock: self._observations[key].append(float(value))
 def snapshot(self):
  with self._lock: return {"counters":dict(self._counters),"observations":{k:tuple(v) for k,v in self._observations.items()}}
 def render_prometheus(self):
  snap=self.snapshot(); lines=[]
  for (name,labels),value in sorted(snap["counters"].items()):
   suffix=",".join(f'{k}="{v}"' for k,v in labels)
   lines.append(f"{name}{{{suffix}}} {value}" if suffix else f"{name} {value}")
  for (name,labels),values in sorted(snap["observations"].items()):
   suffix=",".join(f'{k}="{v}"' for k,v in labels); tag=f"{{{suffix}}}" if suffix else ""
   lines.extend([f"{name}_count{tag} {len(values)}",f"{name}_sum{tag} {sum(values)}"])
  return "\n".join(lines)+("\n" if lines else "")
class ExecutionTelemetry:
 def __init__(self,registry=None): self.registry=registry or MetricsRegistry()
 def record(self,operation,outcome,duration_seconds,*,environment="unknown",reason="none"):
  if operation not in {"dispatch","publish","consume","execute","audit","ack","retry","dead_letter"}: raise ValueError("unsupported operation")
  if outcome not in {"success","failure","deferred","rejected"}: raise ValueError("unsupported outcome")
  self.registry.inc("axis_execution_operations_total",labels={"operation":operation,"outcome":outcome,"environment":environment,"reason":reason})
  self.registry.observe("axis_execution_duration_seconds",duration_seconds,labels={"operation":operation,"outcome":outcome,"environment":environment})
