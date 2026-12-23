"""Compatibility entry point. All handoffs now use explicit capabilities and the agent connector."""
import sys
from handoff import main

if __name__ == "__main__":
    if "--submit" in sys.argv:
        raise SystemExit("Direct submission retired. Review with handoff.py and use the verified connector.")
    main()
