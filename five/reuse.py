# a process number used again between two refreshes: root's process first, then one of ours with the same number.  usage: reuse.py <folder with glances>
import os,subprocess,sys,time
sys.path.insert(0,sys.argv[1])
HELPER='''
import os,signal,sys,time
uid=int(sys.argv[1])
def start(other):
    pid=os.fork()
    if pid==0:
        if other: os.setgid(uid); os.setuid(uid)
        os.execv('/bin/sleep',['sleep','300'])
    return pid
x=start(False); print(x,flush=True)
for line in sys.stdin:
    if line.strip()=='swap':
        os.kill(x,signal.SIGKILL); os.waitpid(x,0); got=0
        for n in range(200):
            with open('/proc/sys/kernel/ns_last_pid','w') as f: f.write(str(x-1))
            got=start(True)
            if got==x: break
            os.kill(got,signal.SIGKILL); os.waitpid(got,0)
        print(got,flush=True)
    else: os.kill(got,signal.SIGKILL); break
'''
h=subprocess.Popen(['sudo','python3','-c',HELPER,str(os.getuid())],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
x=int(h.stdout.readline()); time.sleep(.3)
from glances.processes import glances_processes as g
def row(n):
    g.update(); r=[p for p in g.processlist if p['pid']==x]
    print(f"  refresh {n}: ",[(p['username'],p['name'],'I/O readable' if p.get('io_counters') and p['io_counters'][-1]==1 else 'I/O refused') for p in r] or 'not listed', '| kept:',getattr(g,'fixed_stats',{}).get(x,'-'))
print(sys.argv[1]); row(1); row(2)
h.stdin.write('swap\n'); h.stdin.flush(); y=int(h.stdout.readline()); time.sleep(.3)
print('  same number again:',x==y); row(3); row(4); row(5)
h.stdin.write('end\n'); h.stdin.flush()
