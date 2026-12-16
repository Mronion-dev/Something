#!/usr/bin/env bash

read -rp "Enter our discord token here: " TOKEN
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &> /dev/null && pwd)"

echo "Generating bash script to start your bot."

echo <<EOF > "$SCRIPT_DIR/scripts/run.sh"
#!/usr/bin/env bash

python "$SCRIPT_DIR/src/main.py" --token "$TOKEN"

EOF

chmod +x "$SCRIPT_DIR/scripts/run.sh"

echo "Done"
