# starts N processes of our own that only sleep, then runs the rest of the command line
import subprocess,sys
kids=[subprocess.Popen(['sleep','900'],stdout=subprocess.DEVNULL) for _ in range(int(sys.argv[1]))]
r=subprocess.call(sys.argv[2:])
for k in kids: k.kill()
sys.exit(r)
