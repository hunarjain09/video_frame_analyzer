#!/bin/zsh

# This script demonstrates the subshell scoping issue and its solution.

echo "### Running Example 1: The Subshell Scoping Problem ###"
echo

# --- 1. The Problem: Variable scope in a subshell ---
scoping_issue_example() {
    local found=false
    echo "Initial value of 'found': $found"

    # The `while` loop runs in a subshell because it's on the right side of a pipe.
    # Any variable changes inside this loop will not persist outside of it.
    printf "one\ntwo\nSUCCESS\nfour\n" | while IFS= read -r line; do
        if [[ "$line" == "SUCCESS" ]]; then
            echo "  -> Found 'SUCCESS' inside the loop. Setting found=true"
            found=true # This change only affects the 'found' variable inside the subshell.
        fi
    done

    echo "Final value of 'found' after loop: $found"
    if [[ "$found" == "true" ]]; then
        echo "Result: Success was detected."
    else
        echo "Result: Success was NOT detected."
    fi
}

# Run the first example
scoping_issue_example

echo
echo "-------------------------------------------------"
echo
echo "### Running Example 2: The Temporary File Solution ###"
echo

# --- 2. The Solution: Using a temporary file for communication ---
scoping_solution_example() {
    # Create a temporary file to store the result from the subshell.
    local status_file=$(mktemp)
    # Ensure the temp file is removed when the function exits.
    trap 'rm -f -- "$status_file"' EXIT

    echo "Initial state: Status file is empty."

    printf "one\ntwo\nSUCCESS\nfour\n" | while IFS= read -r line; do
        if [[ "$line" == "SUCCESS" ]]; then
            echo "  -> Found 'SUCCESS' inside the loop. Writing to status file."
            # Write to the status file to communicate with the parent shell.
            echo "true" > "$status_file"
        fi
    done

    # Read the result from the status file.
    local final_status=$(cat "$status_file")

    echo "Final state: Read '$final_status' from status file."
    if [[ "$final_status" == "true" ]]; then
        echo "Result: Success was detected."
    else
        echo "Result: Success was NOT detected."
    fi
}

# Run the second example
scoping_solution_example
