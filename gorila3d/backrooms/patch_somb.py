import json
lines=open('/root/.claude/projects/-home-user/84233df5-1467-568f-87d8-909613b1f4c7.jsonl').read().splitlines()
for n in range(len(lines)-1,0,-1):
    if 'buildSombria' not in lines[n]:continue
    L=json.loads(lines[n]);m=L.get('message',{})
    if not isinstance(m.get('content'),list):continue
    for c in m['content']:
        if c.get('type')=='tool_use' and 'buildSombria' in c['input'].get('command',''):
            cmd=c['input']['command'];i=cmd.index("python3 - <<'EOF'")+len("python3 - <<'EOF'\n");j=cmd.rindex("\nEOF")
            open('patch_somb.py','w').write(cmd[i:j]);print('ok',n,len(cmd[i:j]));raise SystemExit