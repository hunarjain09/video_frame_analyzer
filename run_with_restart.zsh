#!/bin/zsh

# Video processing restart script
# Usage: ./run_with_restart.zsh "uv run python main.py video.mp4 --context 'description' --provider anthropic"

set -e

# Configuration
TIMEOUT_DURATION=${TIMEOUT_DURATION:-60}  # Default 1 minute, can be overridden
MAX_RETRIES=10
RETRY_DELAY=10       # seconds to wait before retry
DEBUG=${DEBUG:-0}    # Set DEBUG=1 to enable debug output

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to log with timestamp
log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1"
}

# Debug logging function
debug_log() {
    if [[ $DEBUG -eq 1 ]]; then
        echo "DEBUG: $1" >&2
    fi
}

# Main execution function
run_command() {
    local cmd="$1"
    local attempt="$2"
    
    log "${BLUE}Attempt $attempt: Starting command${NC}"
    log "Command: $cmd"
    
    # Create a temporary file to store completion status from the subshell
    local status_file=$(mktemp)
    # Ensure the status file is cleaned up when the function returns
    trap 'rm -f -- "$status_file"' EXIT
    
    local exit_code=0
    
    cd "$(dirname "$0")"
    debug_log "Working directory: $(pwd)"
    
    local timeout_cmd="timeout"
    if command -v gtimeout >/dev/null 2>&1; then
        timeout_cmd="gtimeout"
        debug_log "Using gtimeout command"
    else
        debug_log "Using timeout command"
    fi
    
    echo "Running command with real-time output and analysis..."
    echo "Timeout: ${TIMEOUT_DURATION}s"
    echo "----------------------------------------"
    
    debug_log "Piping command through line-by-line analysis: $timeout_cmd $TIMEOUT_DURATION bash -c "$cmd""
    
    # Run the command and process output line-by-line for real-time feedback
    set +e
    $timeout_cmd $TIMEOUT_DURATION bash -c "$cmd" 2>&1 | while IFS= read -r line; do
        echo "$line"

        if echo "$line" | grep -q "Annotations saved to"; then
            # Write to status file to communicate success outside the subshell
            echo "true" > "$status_file"
            local output_file=$(echo "$line" | sed 's/.*Annotations saved to //')
            echo "${GREEN}✓ Found completion signal: Annotations saved to $output_file${NC}"
        elif echo "$line" | grep -q "Processing batch"; then
            echo "${BLUE}Progress: $line${NC}"
        elif echo "$line" | grep -q "frames processed total"; then
            echo "${BLUE}Progress: $line${NC}"
        fi
    done
    exit_code=${PIPESTATUS[0]}
    set -e
    
    debug_log "Command finished with exit code: $exit_code"
    
    if [[ $exit_code -eq 124 ]]; then
        echo
        echo "${YELLOW}⏰ Command timed out after ${TIMEOUT_DURATION} seconds${NC}"
    fi
    
    echo "----------------------------------------"
    echo "Command finished with exit code: $exit_code"
    
    # Read the completion status from the temp file
    local completed_status=$(cat "$status_file")
    
    if [[ "$completed_status" == "true" ]]; then
        log "${GREEN}✓ Processing completed successfully on this attempt!${NC}"
        return 0
    else
        log "${YELLOW}⚠ Processing interrupted or did not complete, will retry${NC}"
        return 1
    fi
}

# Main script
main() {
    if [[ $# -eq 0 ]]; then
        echo "Usage: $0 \"command to run\""
        echo "Example: $0 \"uv run python main.py video.mp4 --context 'description' --provider anthropic\""
        exit 1
    fi
    
    local original_command="$1"
    local command="$original_command"

    # Automatically add -u to python for unbuffered output
    if [[ "$command" == *"python "* ]]; then
        command=$(echo "$command" | sed 's/python /python -u /g')
        log "Unbuffered Python output enabled."
    fi

    local attempt=1

    
    log "${BLUE}Starting video processing with automatic restart${NC}"
    log "Max retries: $MAX_RETRIES"
    log "Timeout per attempt: ${TIMEOUT_DURATION}s"
    log "Retry delay: ${RETRY_DELAY}s"
    log "Working directory: $(pwd)"
    echo
    
    while [[ $attempt -le $MAX_RETRIES ]]; do
        run_command "$command" "$attempt"
        local result=$?
        
        case $result in
            0)
                log "${GREEN}🎉 All processing completed successfully!${NC}"
                exit 0
                ;;
            1)
                if [[ $attempt -lt $MAX_RETRIES ]]; then
                    log "${YELLOW}Waiting ${RETRY_DELAY} seconds before retry...${NC}"
                    sleep $RETRY_DELAY
                    ((attempt++))
                    echo
                    log "${BLUE}--- RESTART $attempt ---${NC}"
                else
                    log "${RED}Maximum retries ($MAX_RETRIES) reached. Giving up.${NC}"
                    exit 1
                fi
                ;;
            2)
                log "${RED}Unrecoverable error. Stopping.${NC}"
                exit 1
                ;;
        esac
    done
}

# Run main function with all arguments
main "$@"