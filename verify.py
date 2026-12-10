#!/usr/bin/env python3
"""Zero-dependency verifier for BLS12-377 Addition Chains (VerifyHash, https://verifyhash.com)."""
import os, re, random, sys

CHAINS = [
    ('bls12_377_fp_sqrt_328s_49m.acc', 'bls12_377_fp_sqrt_steps.txt', 'BLS12-377 Fp sqrt (t-1)/2', 0x1ae3a4617c510eac63b05c06ca1493b1a22d9f300f5138f1ef3622fba094800170b5d44300000008508c00000000001, 0x35c748c2f8a21d58c760b80d94292763445b3e601ea271e3de6c45f741290002e16ba88600000010a11, 328, 49),
    ('bls12_377_fp_cbrt1_372s_56m.acc', 'bls12_377_fp_cbrt1_steps.txt', 'BLS12-377 Fp cbrt (p+2)/9', 0x1ae3a4617c510eac63b05c06ca1493b1a22d9f300f5138f1ef3622fba094800170b5d44300000008508c00000000001, 0x2fcd9602a41e52f994c7c00c11ebb13bcafbc5aac5e5ba91a943cc6a010800028f7c2405555555641d6aaaaaaaaaab, 372, 56),
    ('bls12_377_fp_cbrt2_370s_58m.acc', 'bls12_377_fp_cbrt2_steps.txt', 'BLS12-377 Fp cbrt_helper (p-7)/9', 0x1ae3a4617c510eac63b05c06ca1493b1a22d9f300f5138f1ef3622fba094800170b5d44300000008508c00000000001, 0x2fcd9602a41e52f994c7c00c11ebb13bcafbc5aac5e5ba91a943cc6a010800028f7c2405555555641d6aaaaaaaaaaa, 370, 58),
    ('bls12_377_fp_inv_375s_57m.acc', 'bls12_377_fp_inv_steps.txt', 'BLS12-377 Fp inv (p-2)', 0x1ae3a4617c510eac63b05c06ca1493b1a22d9f300f5138f1ef3622fba094800170b5d44300000008508c00000000001, 0x1ae3a4617c510eac63b05c06ca1493b1a22d9f300f5138f1ef3622fba094800170b5d44300000008508bfffffffffff, 375, 57),
    ('bls12_377_fr_sqrt_203s_31m.acc', 'bls12_377_fr_sqrt_steps.txt', 'BLS12-377 Fr sqrt (t-1)/2', 0x12ab655e9a2ca55660b44d1e5c37b00159aa76fed00000010a11800000000001, 0x12ab655e9a2ca55660b44d1e5c37b00159aa76fed00000010a11, 203, 31),
    ('bls12_377_fr_cbrt_248s_37m.acc', 'bls12_377_fr_cbrt_steps.txt', 'BLS12-377 Fr cbrt (r+2)/9', 0x12ab655e9a2ca55660b44d1e5c37b00159aa76fed00000010a11800000000001, 0x2130b436676bd0998f796ca7c0630002668461c500000001d902aaaaaaaaaab, 248, 37),
    ('bls12_377_fr_inv_251s_39m.acc', 'bls12_377_fr_inv_steps.txt', 'BLS12-377 Fr inv (r-2)', 0x12ab655e9a2ca55660b44d1e5c37b00159aa76fed00000010a11800000000001, 0x12ab655e9a2ca55660b44d1e5c37b00159aa76fed00000010a117fffffffffff, 251, 39),
]

def verify_acc(path, P, E, expS, expM):
    ops = []
    ret_var = None
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('//') or line == 'x = 1': continue
            if line.startswith('return '): ret_var = line.split()[1]; continue
            lhs, rhs = [s.strip() for s in line.split('=')]
            m = re.match(r'double\((\w+)\)', rhs)
            if m: ops.append((lhs, 'dbl', m.group(1), None, 1)); continue
            m = re.match(r'shift\((\w+),\s*(\d+)\)', rhs)
            if m: ops.append((lhs, 'sh', m.group(1), None, int(m.group(2)))); continue
            m = re.match(r'add\(shift\((\w+),\s*(\d+)\),\s*(\w+)\)', rhs)
            if m: ops.append((lhs, 'shadd', m.group(1), m.group(3), int(m.group(2)))); continue
            m = re.match(r'add\((\w+),\s*(\w+)\)', rhs)
            if m: ops.append((lhs, 'add', m.group(1), m.group(2), 0)); continue
            raise ValueError(f'Unparsed: {line}')
    env = {'x': 1}; nS = 0; nM = 0
    for lhs, kind, a, b, s in ops:
        if kind == 'dbl': env[lhs] = env[a] * 2; nS += 1
        elif kind == 'sh': env[lhs] = env[a] << s; nS += s
        elif kind == 'add': env[lhs] = env[a] + env[b]; nM += 1
        elif kind == 'shadd': env[lhs] = (env[a] << s) + env[b]; nS += s; nM += 1
    assert env[ret_var] == E, f'Symbolic mismatch in {path}'
    assert nS == expS and nM == expM, f'Count mismatch in {path}: {nS}S+{nM}M != {expS}S+{expM}M'
    last_use = {}
    for idx, (lhs, kind, a, b, s) in enumerate(ops):
        last_use[a] = idx
        if b: last_use[b] = idx
    last_use[ret_var] = len(ops)
    live = {'x'}; max_live = 1
    for idx, (lhs, kind, a, b, s) in enumerate(ops):
        live.add(lhs)
        if len(live) > max_live: max_live = len(live)
        for v in list(live):
            if last_use.get(v, -1) <= idx: live.remove(v)
    rng = random.Random(20260401)
    for _ in range(100):
        base = rng.randrange(2, P - 1)
        fenv = {'x': base}
        for lhs, kind, a, b, s in ops:
            if kind == 'dbl': fenv[lhs] = (fenv[a] * fenv[a]) % P
            elif kind == 'sh':
                v = fenv[a]
                for _k in range(s): v = (v * v) % P
                fenv[lhs] = v
            elif kind == 'add': fenv[lhs] = (fenv[a] * fenv[b]) % P
            elif kind == 'shadd':
                v = fenv[a]
                for _k in range(s): v = (v * v) % P
                fenv[lhs] = (v * fenv[b]) % P
        assert fenv[ret_var] == pow(base, E, P), f'Modular check failed in {path}'
    return nS, nM, max_live

def verify_steps(path, E, expS, expM):
    vals = [1]; nS = 0; nM = 0
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'): continue
            k, i, j = [int(x) for x in line.split()]
            assert k == len(vals) and 0 <= i < k and 0 <= j < k
            if i == j: nS += 1
            else: nM += 1
            vals.append(vals[i] + vals[j])
    assert vals[-1] == E and nS == expS and nM == expM

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    for acc, steps, label, P, E, expS, expM in CHAINS:
        nS, nM, regs = verify_acc(os.path.join(base_dir, acc), P, E, expS, expM)
        verify_steps(os.path.join(base_dir, steps), E, expS, expM)
        print(f'[PASS 100/100] {label:32s}: {nS+nM:3d} ops = {nS:3d}S + {nM:2d}M | 0.80={0.8*nS+nM:6.2f} | 0.92={0.92*nS+nM:6.2f} | regs={regs}')
    print(f'\nALL {len(CHAINS)}/{len(CHAINS)} CHAINS ({len(CHAINS)*100}/{len(CHAINS)*100} modular checks) VERIFIED PASS!')

if __name__ == '__main__':
    main()
