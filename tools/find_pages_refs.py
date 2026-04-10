import os
for root,dirs,files in os.walk('.'):
    for f in files:
        if f.endswith('.py'):
            p=os.path.join(root,f)
            try:
                s=open(p,encoding='utf-8').read()
            except Exception:
                continue
            if 'from pages' in s or 'import pages' in s or 'pages.' in s:
                print(p)
                for i,l in enumerate(s.splitlines(),1):
                    if 'from pages' in l or 'import pages' in l or 'pages.' in l:
                        print(f" {i}: {l}")
                print()
