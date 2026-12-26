# Is any process judged differently than by psutil?  usage: same.py <folder with glances> <seconds>
# Many short processes; every one is asked again and again for 30 rounds, also when it has ended or its number belongs to another process.
import os,random,subprocess,sys,time
sys.path.insert(0,sys.argv[1])
import psutil
from glances.processes import GlancesProcesses as G
real=psutil.Process.is_running; calls=[0]
def counted(self): calls[0]+=1; return real(self)
psutil.Process.is_running=counted
end=time.time()+float(sys.argv[2]); random.seed(1); held=[]; kids=[]; n=asked=bad=gone=again=rounds=0
while time.time()<end:
    rounds+=1
    kids=[k for k in kids if k.poll() is None]
    for _ in range(40):
        k=subprocess.Popen(['sleep',random.choice(('0','.01','.1','.4'))]); kids.append(k)
        try: held.append([psutil.Process(k.pid),psutil.Process(k.pid),0])   # one object for each of the two ways
        except psutil.NoSuchProcess: pass
    for h in held:
        a,b,_=h; h[2]+=1; n+=1
        fresh=real(b); c=calls[0]; mine=G.is_running(a); asked+=calls[0]-c
        if not fresh: gone+=1; again+=os.path.exists(f'/proc/{a.pid}')
        # ended between the two questions: then psutil must say so now
        if mine!=fresh and (mine or real(b)): bad+=1; print('WRONG',a.pid,'mine',mine,'psutil',fresh)
    held=[h for h in held if h[2]<30]
print(f"{rounds} rounds, {n} questions, {asked} passed on to psutil, {gone} times the process had ended, {again} times its number belonged to another one; judged wrongly: {bad}")
