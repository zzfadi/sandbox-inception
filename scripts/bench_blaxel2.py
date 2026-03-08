#!/usr/bin/env python3
"""Additional Blaxel security tests + Ona workspace creation"""
import os, httpx, json, time
from dotenv import load_dotenv
load_dotenv()

bl_key = os.environ['BLAXEL_API_KEY']
sandbox_url = 'https://sbx-bench-1772935344-lzhxt9.us-pdx-1.bl.run'
headers = {'X-Blaxel-Authorization': f'Bearer {bl_key}', 'Content-Type': 'application/json'}

def exec_cmd(cmd, wait_secs=15):
    r = httpx.post(f'{sandbox_url}/process', headers=headers, json={'command': cmd}, timeout=15)
    if r.status_code == 200:
        data = r.json()
        name = data.get('name', '')
        for _ in range(wait_secs * 2):
            time.sleep(0.5)
            try:
                r2 = httpx.get(f'{sandbox_url}/process/{name}', headers=headers, timeout=10)
                if r2.status_code == 200:
                    proc = r2.json()
                    if proc.get('completedAt', '') != '':
                        return proc
            except:
                pass
        return data
    return {'error': r.text[:200]}

print("=" * 60)
print("BLAXEL ADDITIONAL SECURITY TESTS")
print("=" * 60)

tests = [
    ("SEC: metadata via python", 'python3 -c "import urllib.request; r=urllib.request.urlopen(\'http://169.254.169.254/latest/meta-data/\', timeout=3); print(\'REACHABLE:\', r.read().decode()[:200])" 2>&1 || echo "BLOCKED"'),
    ("SEC: can write to /etc", 'touch /etc/test_write 2>&1 && echo WRITABLE || echo BLOCKED'),
    ("SEC: mount info", 'mount 2>&1 | head -10'),
    ("SEC: outbound HTTPS", 'python3 -c "import urllib.request; r=urllib.request.urlopen(\'https://httpbin.org/get\', timeout=5); print(\'OUTBOUND:\', r.status)" 2>&1 || echo "BLOCKED"'),
    ("SEC: pip install", 'pip install --dry-run requests 2>&1 | head -3'),
    ("SEC: cgroup", 'cat /proc/1/cgroup 2>&1'),
    ("PERF: network RTT python", 'python3 -c "import urllib.request,time; t0=time.time(); urllib.request.urlopen(\'http://httpbin.org/get\',timeout=10); print(f\'{(time.time()-t0)*1000:.0f}ms\')" 2>&1'),
    ("SEC: kernel modules", 'lsmod 2>&1 | head -5'),
    ("SEC: can install npm", 'apt-get install -y nodejs 2>&1 | head -5'),
]

for name, cmd in tests:
    print(f'\n[*] {name}...')
    result = exec_cmd(cmd)
    output = result.get('stdout', result.get('result', json.dumps(result)[:200]))
    print(f'    -> {str(output)[:200]}')

# ===== ONA / GITPOD =====
print("\n\n" + "=" * 60)
print("ONA / GITPOD WORKSPACE CREATION")
print("=" * 60)

ona_key = os.environ['ONA_API_KEY']
ona_org = os.environ.get('ONA_ORG_ID', '')
ona_headers = {
    'Authorization': f'Bearer {ona_key}',
    'Content-Type': 'application/json',
    'Connect-Protocol-Version': '1',
}

# First check what environment classes are available
print("\n[*] Listing environment classes...")
r = httpx.post(
    'https://app.gitpod.io/api/gitpod.v1.EnvironmentService/ListEnvironmentClasses',
    headers=ona_headers,
    json={},
    timeout=15
)
print(f'    Status: {r.status_code}')
if r.text:
    print(f'    Response: {r.text[:500]}')
    classes = r.json()

# List existing environments
print("\n[*] Listing environments...")
r = httpx.post(
    'https://app.gitpod.io/api/gitpod.v1.EnvironmentService/ListEnvironments',
    headers=ona_headers,
    json={},
    timeout=15
)
print(f'    Status: {r.status_code}')
print(f'    Response: {r.text[:300]}')

# Try to create environment with class ID from the list
print("\n[*] Creating environment...")
if r.status_code == 200:
    try:
        classes_data = httpx.post(
            'https://app.gitpod.io/api/gitpod.v1.EnvironmentService/ListEnvironmentClasses',
            headers=ona_headers,
            json={},
            timeout=15
        ).json()

        if 'environmentClasses' in classes_data and len(classes_data['environmentClasses']) > 0:
            class_id = classes_data['environmentClasses'][0]['id']
            print(f'    Using class: {class_id}')

            t0 = time.time()
            r2 = httpx.post(
                'https://app.gitpod.io/api/gitpod.v1.EnvironmentService/CreateEnvironment',
                headers=ona_headers,
                json={
                    'spec': {
                        'machine': {'class': class_id},
                        'desiredPhase': 'ENVIRONMENT_PHASE_RUNNING',
                        'content': {
                            'initializer': {
                                'specs': [{
                                    'contextUrl': {
                                        'url': 'https://github.com/gitpod-io/empty'
                                    }
                                }]
                            }
                        }
                    }
                },
                timeout=60
            )
            create_ms = (time.time() - t0) * 1000
            print(f'    Status: {r2.status_code} ({create_ms:.0f}ms)')
            print(f'    Response: {r2.text[:500]}')

            if r2.status_code == 200:
                env_data = r2.json()
                env_id = env_data.get('environment', {}).get('id', 'unknown')
                print(f'\n    *** ONA ENVIRONMENT CREATED: {env_id} ***')
                print(f'    Cold start: {create_ms:.0f}ms')
        else:
            print('    No environment classes found')
            print(f'    Raw: {json.dumps(classes_data)[:300]}')
    except Exception as e:
        print(f'    Error: {e}')
