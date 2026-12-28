import sys

if sys.argv[1:] == ["--total"]:
    print("Total: 3")
elif sys.argv[1:] == ["--legacy"]:
    print("Use --total", file=sys.stderr)
    sys.exit(2)
else:
    print("3")
