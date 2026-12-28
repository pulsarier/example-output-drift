import json
import sys

key = sys.argv[1]
record = json.load(sys.stdin)
if key not in record:
    print("Missing field " + key, file=sys.stderr)
    sys.exit(1)
print(record[key])
