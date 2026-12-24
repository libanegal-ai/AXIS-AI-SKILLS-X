"""Dependency-free, bounded-cardinality Prometheus request metrics."""
from __future__ import annotations
import threading
BUCKETS=(0.1,0.25,0.5,1.0,2.5,5.0,10.0)
class RequestMetrics:
 def __init__(self):
  self._lock=threading.Lock();self._counts={};self._durations={}
 def record(self,route,status,duration):
  key=(route,str(status))
  with self._lock:
   self._counts[key]=self._counts.get(key,0)+1
   bucket_counts=self._durations.setdefault(route,[0]*(len(BUCKETS)+1))
   for i,b in enumerate(BUCKETS):
    if duration<=b:bucket_counts[i]+=1
   bucket_counts[-1]+=1
 def render(self):
  with self._lock:counts=dict(self._counts);durations={k:list(v) for k,v in self._durations.items()}
  lines=["# HELP axis_http_requests_total Total HTTP requests by bounded route and status.","# TYPE axis_http_requests_total counter"]
  for (route,status),count in sorted(counts.items()):
   lines.append(f'axis_http_requests_total{{route="{route}",status="{status}"}} {count}')
  lines.extend(["# HELP axis_http_request_duration_seconds Request duration histogram in seconds.","# TYPE axis_http_request_duration_seconds histogram"])
  for route,values in sorted(durations.items()):
   for i,b in enumerate(BUCKETS):
    lines.append(f'axis_http_request_duration_seconds_bucket{{route="{route}",le="{b}"}} {values[i]}')
   lines.append(f'axis_http_request_duration_seconds_bucket{{route="{route}",le="+Inf"}} {values[-1]}')
   lines.append(f'axis_http_request_duration_seconds_count{{route="{route}"}} {values[-1]}')
  return ("\n".join(lines)+"\n").encode("utf-8")
