import json
import sys

if sys.argv[1:] == ["show"]:
    print(json.dumps({"tracking_id": "P42"}))
elif sys.argv[1:] == ["status"]:
    print("In transit")
else:
    print("Choose show or status", file=sys.stderr)
    sys.exit(2)
