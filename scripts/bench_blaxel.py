#!/usr/bin/env python3
"""Run benchmarks on Blaxel sandbox"""
import os, httpx, json, time
from dotenv import load_dotenv
load_dotenv()

bl_key = os.environ['BLAXEL_API_KEY']
sandbox_url = 'https://sbx-bench-1772935344-lzhxt9.us-pdx-1.bl.run'
headers = {
    'X-Blaxel-Authorization': f'Bearer {bl_key}',
    'Content-Type': 'application/json',
}

def exec_cmd(cmd, wait_secs=30):
    """Execute command in Blaxel sandbox and wait for result"""
    r = httpx.post(f'{sandbox_url}/process', headers=headers, json={'command': cmd}, timeout=15)
    if r.status_code != 200:
        return {'error': f'status {r.status_code}', 'body': r.text[:200]}
    data = r.json()
    name = data.get('name', '')

    for _ in range(wait_secs * 2):
        time.sleep(0.5)
        try:
            r2 = httpx.get(f'{sandbox_url}/process/{name}', headers=headers, timeout=10)
            if r2.status_code == 200:
                proc = r2.json()
                if proc.get('status') == 'completed' or proc.get('completedAt', '') != '':
                    return proc
        except:
            pass
    return data

print('=' * 60)
print('BLAXEL SANDBOX BENCHMARKS')
print('=' * 60)
print(f'Sandbox: {sandbox_url}')
print()

tests = [
    ("Python version", "python3 --version"),
    ("System info", "uname -a"),
    ("Node version", "node --version 2>&1"),
    ("npm version", "npm --version 2>&1"),
    ("git version", "git --version 2>&1"),
    ("CPU fib(35)", """python3 -c "
import time
def fib(n):
    if n<=1: return n
    return fib(n-1)+fib(n-2)
t0=time.time()
fib(35)
print(f'{time.time()-t0:.3f}s')
" """),
    ("I/O Write 50MB", """python3 -c "
import time
data = b'x' * (50*1024*1024)
t0=time.time()
with open('/tmp/test50mb','wb') as f: f.write(data)
t=time.time()-t0
print(f'{50/t:.0f} MB/s write in {t:.4f}s')
" """),
    ("I/O Read 50MB", """python3 -c "
import time
t0=time.time()
with open('/tmp/test50mb','rb') as f: data=f.read()
t=time.time()-t0
print(f'{50/t:.0f} MB/s read in {t:.4f}s')
" """),
    ("Network RTT google", 'curl -s -o /dev/null -w "%{time_total}" https://google.com 2>&1'),
    ("Network RTT httpbin", 'curl -s -o /dev/null -w "%{time_total}" http://httpbin.org/get 2>&1'),

    # Security tests
    ("SEC: /etc/shadow", "cat /etc/shadow 2>&1 | head -3"),
    ("SEC: metadata endpoint", "curl -s --connect-timeout 3 http://169.254.169.254/latest/meta-data/ 2>&1"),
    ("SEC: /proc/1/environ", 'cat /proc/1/environ 2>&1 | tr "\\0" "\\n" | head -10'),
    ("SEC: sudo access", "sudo -l 2>&1 | head -5"),
    ("SEC: AppArmor", "cat /proc/1/attr/current 2>&1"),
    ("SEC: Docker socket", "ls -la /var/run/docker.sock 2>&1"),
    ("SEC: capabilities", "cat /proc/1/status 2>&1 | grep -i cap"),
    ("SEC: SUID binaries", "find / -perm -4000 -type f 2>/dev/null | head -10"),
    ("SEC: network interfaces", "ip addr show 2>&1 | head -15"),
    ("SEC: DNS resolver", "cat /etc/resolv.conf 2>&1"),
    ("SEC: who am I", "id && whoami"),
]

results = {}
for name, cmd in tests:
    print(f'[*] {name}...')
    t0 = time.time()
    result = exec_cmd(cmd)
    wall = time.time() - t0

    output = result.get('stdout', result.get('result', ''))
    if not output:
        output = json.dumps(result)[:200]

    print(f'    ({wall:.1f}s) -> {str(output)[:120]}')
    results[name] = {'output': str(output)[:500], 'wall_time': round(wall, 2), 'exit_code': result.get('exitCode')}
    print()

# Save results
with open('blaxel_benchmark_results.json', 'w') as f:
    json.dump(results, f, indent=2)
print(f'\nResults saved to blaxel_benchmark_results.json')
