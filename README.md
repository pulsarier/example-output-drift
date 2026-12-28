# example-output-drift

Find the README example that stopped working after a CLI changed. Check the output a reader sees, the error stream, the exit code and the next command that consumes the result.

Install with **npx skills add pulsarier/example-output-drift --skill example-output-drift** or extract the release folder into your agent's skills directory.

Ask the agent to audit a guide against redacted captures, cite the changed examples and trace any failures into later commands. Supply the CLI version and working directory.

## Run the two fictional projects

Use Python 3.11+ from the skill folder. The examples use only the standard library.

    python demo.py
    python scripts/check.py examples/parcel/README.md examples/parcel/observed.json
    python scripts/check.py examples/count/README.md examples/count/observed.json
    python -m unittest -v

The demo runs fixed local Python commands with synthetic inputs. It passes the captured parcel output to the selector on stdin and prints the results. The comparison commands use the bundled snapshots. Both intentionally exit 1. The tests compare fresh runs against those snapshots.

| Example | Documentation | Observed |
| --- | --- | --- |
| [Parcel show](examples/parcel/README.md) | JSON contains id | JSON contains tracking_id |
| Parcel pick | P42 | Missing field id on stderr and exit 1 |
| Parcel status | In transit | Matches |
| [Count total](examples/count/README.md) | Count: 3 | Total: 3 |
| Count legacy | 3 | Empty stdout, Use --total on stderr and exit 2 |
| Count plain | 3 | Matches |

From examples/parcel the corrected example uses **python parcel.py show | python pick.py tracking_id**. The test suite passes the producer's output directly to the corrected selector and verifies P42 with exit 0. It also checks the revised guide in memory. For the count project replace the obsolete legacy example with the supported --total option and update the output label.

## Prepare your own comparison

Mark transcripts in a Markdown copy using the following format. Put fences at column one and give each example a unique ID.

    ```example lookup
    $ tool lookup missing
    [stderr]
    Record unavailable
    [exit 1]
    ```

The first line after the opening fence must contain one command prefixed by a dollar sign and a space. Following lines belong to stdout until the optional [stderr] marker. The optional final [exit N] sets the expected integer status. Defaults are empty streams and exit 0. Reserve these marker lines for metadata. Review prompt continuations, interactive terminal sessions and ellipses manually.

Supply a UTF-8 JSON file keyed by the same IDs. Each object needs command without the prompt, stdout and stderr as strings and exit as an integer. See the [parcel captures](examples/parcel/observed.json). Capture each command separately in a reviewed environment. For a pipeline record the final process status and check the producer separately.

    python scripts/check.py guide.md captures.json

The checker reads files locally and never executes the command strings. It requires identical example IDs and command text. JSON findings include the opening fence line and unified diffs per stream. Exit 0 indicates a match, 1 indicates drift and 2 indicates an input error.

Python splitlines normalizes line boundaries and ignores a single final newline. Spaces, blank lines, JSON key order and ANSI escape sequences can trigger differences. Review volatile values and terminal formatting manually. A matching snapshot only covers the version and environment in which it was captured. Reports include raw output, so redact sensitive inputs before sharing.

MIT license
