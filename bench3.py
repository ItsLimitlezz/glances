# CPU time of one collection of the process list. usage: bench.py <folder with glances> [hide]
import sys,time
sys.path.insert(0,sys.argv[1])
from glances.processes import glances_processes as g
import psutil
if 'hide' in sys.argv: g.disable_kernel_threads()
time.sleep(6)  # udev starts helpers when a container starts, they end after 3 s
g.update(); time.sleep(.3); g.update(); t=[]
for _ in range(25):
    a=time.process_time() if sys.platform!='win32' else time.perf_counter()
    g.update()
    t.append(((time.process_time() if sys.platform!='win32' else time.perf_counter())-a)*1000); time.sleep(.05)
t.sort()
kt=sum(g.is_kernel_thread(p) for p in psutil.pids()) if sys.platform=='linux' else 0
print(f"{sys.argv[1]:5s} {'hide' if 'hide' in sys.argv else '':5s} {len(g.processlist):4d} processes ({kt} kernel threads on the machine)  median {t[len(t)//2]:6.1f} ms  best {t[0]:6.1f} ms")
if sys.platform=='linux':
    # the list of Glances against the pids of /proc, before and after the same update
    want=lambda: {p for p in psutil.pids() if not ('hide' in sys.argv and g.is_kernel_thread(p))}
    x=want(); g.update(); y=want(); mine={p['pid'] for p in g.processlist}
    print(f"      missing {len((x&y)-mine)}, too many {len(mine-(x|y))}")
