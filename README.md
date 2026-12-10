# BLS12-377 — Constant-Time Addition Chains for Base & Scalar Field Inversion, Square Root, and Cube Root

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25050178.svg)](https://doi.org/10.5281/zenodo.25050178)

Author: **VerifyHash** (<https://verifyhash.com>)  
Date: 2026

Verified, constant-time addition chains for **BLS12-377** (used in **Aleo**, **Arkworks**, **Zexe**, and **Consensys `gnark-crypto`**) covering base-field (`Fp`, 377-bit) and scalar-field (`Fr`, 253-bit) Tonelli–Shanks square roots, cube roots, and Fermat inversions.

## Summary & Comparison vs Live 2026 Production Code (`Consensys/gnark-crypto`)

`Consensys/gnark-crypto` ships five fixed exponentiation chains for BLS12-377 (generated with `mmcloughlin/addchain` v0.4.0; counts taken from the generated code at commit [`e2877ae`](https://github.com/Consensys/gnark-crypto/tree/e2877ae1b6d32242e73372af127e5cd96d62cc46), 2026-12-08). The chains here compute the same exponents with **`6` to `15` fewer operations** (`9` to `19` fewer multiplications, at most `4` more squarings), so they are cheaper at every `S/M < 3`, which covers every practical field implementation. For `p - 2` and `r - 2` no shipped Fermat chain was found to compare against; plain binary exponentiation is shown for reference.

| Operation | Chain File | **Ops (`S + M`)** | `0.80S+M` | `0.92S+M` | Regs | Upstream Baseline (`gnark-crypto` / binary) | Margin |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| BLS12-377 Fp sqrt (t-1)/2 | `bls12_377_fp_sqrt_328s_49m.acc` | **`377` (`328S + 49M`)** | `311.40` | `350.76` | 13 | Consensys/gnark-crypto `386` (`325S+61M`) | **`-9` ops (`-12M`, `-9.60M` @ 0.80)** |
| BLS12-377 Fp cbrt (p+2)/9 | `bls12_377_fp_cbrt1_372s_56m.acc` | **`428` (`372S + 56M`)** | `353.60` | `398.24` | 13 | Consensys/gnark-crypto `443` (`368S+75M`) | **`-15` ops (`-19M`, `-15.80M` @ 0.80)** |
| BLS12-377 Fp cbrt_helper (p-7)/9 | `bls12_377_fp_cbrt2_370s_58m.acc` | **`428` (`370S + 58M`)** | `354.00` | `398.40` | 12 | Consensys/gnark-crypto `443` (`368S+75M`) | **`-15` ops (`-17M`, `-15.40M` @ 0.80)** |
| BLS12-377 Fp inv (p-2) | `bls12_377_fp_inv_375s_57m.acc` | **`432` (`375S + 57M`)** | `357.00` | `402.00` | 11 | binary `554` (`376S+178M`) | `-122` ops vs binary |
| BLS12-377 Fr sqrt (t-1)/2 | `bls12_377_fr_sqrt_203s_31m.acc` | **`234` (`203S + 31M`)** | `193.40` | `217.76` | 9 | Consensys/gnark-crypto `242` (`199S+43M`) | **`-8` ops (`-12M`, `-8.80M` @ 0.80)** |
| BLS12-377 Fr cbrt (r+2)/9 | `bls12_377_fr_cbrt_248s_37m.acc` | **`285` (`248S + 37M`)** | `235.40` | `265.16` | 12 | Consensys/gnark-crypto `291` (`245S+46M`) | **`-6` ops (`-9M`, `-6.60M` @ 0.80)** |
| BLS12-377 Fr inv (r-2) | `bls12_377_fr_inv_251s_39m.acc` | **`290` (`251S + 39M`)** | `239.80` | `269.92` | 11 | binary `384` (`252S+132M`) | `-94` ops vs binary |

Neither these chains nor the baselines are proved optimal.

### Shorter chains since published

On 10 December 2026, [additionchains.com](https://additionchains.com/LargeChains.html) (Neill Clift, with his Crouton search program) listed shorter chains for all seven exponents, built from the BLS12-377 curve parameter: Fp sqrt `359`, Fp cbrt and cbrt_helper `412`, Fp inv `417`, Fr sqrt `224`, Fr cbrt `278`, Fr inv `284`. We checked all seven against the exponents derived from the curve parameter, and they pass. The chains in this repository are listed there as the earlier VerifyHash entries.

## Field Parameters

```text
Fp (377-bit prime):
p = 0x01ae3a4617c510eac63b05c06ca1493b1a22d9f300f5138f1ef3622fba094800170b5d44300000008508c00000000001

Fr (253-bit prime):
r = 0x12ab655e9a2ca55660b44d1e5c37b00159aa76fed00000010a11800000000001
```

## Quick Verification

```bash
python3 verify.py
```

Checks all 7 `.acc` schedules and explicit `_steps.txt` chains from `{1}`, exact `(S, M)` counts, peak live registers, and 100 random modular exponentiations per chain (`700/700` total) with zero external dependencies.

## Cite

VerifyHash (2026). *BLS12-377: constant-time addition chains for base- and scalar-field square root, cube root and inversion.* Zenodo. <https://doi.org/10.5281/zenodo.25050178>

## License

MIT License — free for use in cryptographic libraries with attribution.
