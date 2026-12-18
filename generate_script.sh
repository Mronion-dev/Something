
#!/usr/bin/env bash

read -rsp "Enter your Discord token here: " TOKEN
echo

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)"

echo "Generating bash script to start your bot."

mkdir -p "$SCRIPT_DIR/scripts"

cat <<EOF > "$SCRIPT_DIR/scripts/run.sh"
#!/usr/bin/env bash

set -e

SCRIPT_DIR="$SCRIPT_DIR"
VENV_DIR="\$SCRIPT_DIR/venv"
REQUIREMENTS="\$SCRIPT_DIR/requirements.txt"
PYTHON="\$VENV_DIR/bin/python"

# Create virtual environment if it doesn't exist
if [[ ! -d "\$VENV_DIR" ]]; then
    echo "Creating Python virtual environment..."
    python3 -m venv "\$VENV_DIR"
fi

# Check that the venv Python executable exists
if [[ ! -x "\$PYTHON" ]]; then
    echo "Error: Virtual environment is broken."
    exit 1
fi

# Install/update dependencies
if [[ -f "\$REQUIREMENTS" ]]; then
    echo "Checking Python dependencies..."
    "\$PYTHON" -m pip install -r "\$REQUIREMENTS"
else
    echo "Warning: requirements.txt not found."
fi

# Start bot
echo "Starting Discord bot..."
exec "\$PYTHON" "\$SCRIPT_DIR/src/main.py" --token "$TOKEN"

EOF

cat <<EOF > "$SCRIPT_DIR/scripts/rund.sh"
#!/usr/bin/env bash

exec "\$PYTHON" "\$SCRIPT_DIR/src/main.py" --token "$TOKEN" --debug

EOF

chmod +x "$SCRIPT_DIR/scripts/run.sh"

echo "Done!"
