# CPU time of one collection of the process list. usage: bench.py <folder with glances> [hide]
import sys,time
sys.path.insert(0,sys.argv[1])
from glances.processes import glances_processes as g
import psutil
if 'hide' in sys.argv: g.disable_kernel_threads()
g.update(); time.sleep(.3); g.update(); t=[]
for _ in range(25):
    a=time.process_time() if sys.platform!='win32' else time.perf_counter()
    g.update()
    t.append(((time.process_time() if sys.platform!='win32' else time.perf_counter())-a)*1000); time.sleep(.05)
t.sort()
kt=sum(g.is_kernel_thread(p) for p in psutil.pids()) if sys.platform=='linux' else 0
print(f"{sys.argv[1]:5s} {'hide' if 'hide' in sys.argv else '':5s} {len(g.processlist):4d} processes ({kt} kernel threads on the machine)  median {t[len(t)//2]:6.1f} ms  best {t[0]:6.1f} ms")
