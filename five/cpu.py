# CPU time Glances itself needs, with N other processes on the machine.  usage: cpu.py <N> <refreshes> <seconds between> [glances args…]
import os,pty,sys,time,subprocess,resource,select,struct,fcntl,termios
N,R,S=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; args=sys.argv[4:]
kids=[subprocess.Popen(['sleep','600'],stdout=subprocess.DEVNULL) for _ in range(N)]
def run(refreshes):
    t0=time.perf_counter(); first=None; n=0
    pid,fd=pty.fork()
    if pid==0:
        os.execv(sys.executable,[sys.executable,'-m','glances','-t',S,'--stop-after',str(refreshes)]+args)
    fcntl.ioctl(fd,termios.TIOCSWINSZ,struct.pack('HHHH',int(os.environ.get('LINES',60)),int(os.environ.get('COLUMNS',200)),0,0))
    while True:
        try: b=os.read(fd,65536)
        except OSError: break
        if not b: break
        n+=len(b)
        if first is None and n>2000: first=time.perf_counter()-t0
    _,st,ru=os.wait4(pid,0)
    return ru.ru_utime+ru.ru_stime,time.perf_counter()-t0,ru.ru_maxrss/1024,n,first,st
a=run(2); b=run(R)
per=(b[0]-a[0])/(R-2)*1000
print(f"processes {N:5d}  args {args}  CPU per refresh {per:7.1f} ms  (start+2 refreshes {a[0]:.2f} s cpu, first screen {a[4] or -1:.2f} s)  max memory {b[2]:.0f} MB  output {b[3]//R} bytes/refresh  exit {b[5]}")
for k in kids: k.kill()
