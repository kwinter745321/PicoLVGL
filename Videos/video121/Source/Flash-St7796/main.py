import sys
import select
import time

TIMEOUT = 5
try:
    poller = select.poll()
    poller.register(sys.stdin, select.POLLIN)

    print(f"\nDo Control-C within {TIMEOUT} seconds to exit to REPL...")

    # Wait for input up to TIMEOUT * 1000 milliseconds
    events = poller.poll(TIMEOUT * 1000)

    if events:
        # Clear the pressed key(s) from the input buffer
        while poller.poll(0):
            sys.stdin.read(1)
        print("Key detected! Dropping to REPL...")
        raise KeyboardInterrupt 

    print("Timeout reached. Starting main program...")
    import timer_st7796
except KeyboardInterrupt:
    print("Control-C detected! Dropping to REPL...")
