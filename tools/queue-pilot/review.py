"""Independent deterministic fixture reviewer. Only reads supplied stdin."""
import json
import sys

record = json.load(sys.stdin)
sys.exit(0 if record == {
    "plan": "pilot-heading",
    "baseline": "absent",
    "observed": "GoNorth local pilot\n",
} else 1)
