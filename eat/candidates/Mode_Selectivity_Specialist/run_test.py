import sys
import traceback
from pathlib import Path

try:
    p = Path("gemini-workspace/eat/candidates/Mode_Selectivity_Specialist").resolve()
    sys.path.insert(0, str(p))
    import tune_champion
    print("tune_champion imported successfully!")
except Exception as exc:
    print("Caught exception:")
    traceback.print_exc()
