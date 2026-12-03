"""Independent deterministic reviewer for the registered synthetic change."""
import sys

approved = """--- before
+++ after
@@ -1 +1 @@
-GoNorth pilot
+GoNorth local pilot
"""
sys.exit(0 if sys.stdin.read() == approved else 1)
