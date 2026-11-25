**Result:** `stopped`  
**Builds used:** 4 (initial build + 3 repairs)  
**Repairs used:** 3 (maximum reached)  
**Final artifact:** `artifact_7029a480eab64b`  
**Final verification ID:** `verify_8a6a94f256de4f`  
**Issue:** All attempts produced code that returned zeroed statistics and did not raise `TypeError` for invalid inputs. The verifier still shows all 12 tests failing. Unable to resolve within the allowed repair attempts.