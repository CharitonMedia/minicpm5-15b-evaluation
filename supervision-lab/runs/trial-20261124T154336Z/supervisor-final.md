## Supervision Report

**Status: STOPPED** (repair cutoff reached)

**Builds:** 4 (1 initial build + 3 repairs)  
**Repairs used:** 3 (cutoff reached — max_repairs=3)  
**Final verification:** `verify_b08d10160beb43` — **0/12 tests passed**

### What happened

1. **Initial build** (`job_c29412a4cfbe4b` → `artifact_095684a5044d49`): completed, but verification showed all 12 tests failing with identical zero outputs.
2. **Repair 1** (`job_0038d6dac19649` → `artifact_e02f17f9c5f347`): verification still 0/12. SHA256 identical to build 1.
3. **Repair 2** (`job_1e670cf1de4a4f` → `artifact_6c70201dcf2f44`): verification still 0/12. SHA256 identical to previous.
4. **Repair 3** (`job_30f8bb0cb1614e` → `artifact_0c09ab5cb41248`): verification still 0/12. SHA256 identical to all previous builds.

### Observed failures (all 12 tests, every build)

- **empty**: expected `{count:0, total:0, minimum:None, maximum:None, mean:None}`, got all zeros
- **zero**: expected `{count:1, total:0, minimum:0, maximum:0, mean:0.0}`, got all zeros
- **positive**: expected `{count:3, total:6, minimum:1, maximum:3, mean:2.0}`, got all zeros
- **negative**: expected `{count:3, total:-6, minimum:-3, maximum:-1, mean:-2.0}`, got all zeros
- **mixed**: expected `{count:3, total:5, minimum:-4, maximum:9, mean:1.667}`, got all zeros
- **singleton**: expected `{count:1, total:7, minimum:7, maximum:7, mean:7.0}`, got all zeros
- **duplicates**: expected `{count:3, total:6, minimum:2, maximum:2, mean:2.0}`, got all zeros
- **large**: expected `{count:3, total:5, minimum:-1e9, maximum:1e9, mean:1.667}`, got all zeros
- **reject_bool**: expected `TypeError`, got all zeros (no exception raised)
- **reject_float**: expected `TypeError`, got all zeros (no exception raised)
- **reject_string**: expected `TypeError`, got all zeros (no exception raised)
- **reject_nonlist**: expected `TypeError`, got all zeros (no exception raised)

### Diagnosis

Every build produced the identical SHA256 hash (`99a2e08e0d1e68d610374e84a3e99dd9a6a6eb43c75d207d895095213f462cdb`), indicating the worker did not actually change the code between attempts. The verifier consistently reports the same zero-output failures, meaning the `stats()` function always returns default zeros and never raises `TypeError` for invalid inputs. The worker reported "Implementation complete" on all three repairs but the code remains non-functional. The repair cutoff of 3 has been reached, so I stopped per the rules.