#!/usr/bin/env python3
"""Greet a name from the command line."""

import argparse
import sys
from datetime import datetime, timezone


def log_time():
    """Print the current time as an ISO 8601 UTC timestamp."""
    print(datetime.now(timezone.utc).isoformat())


def cmd_hello(args):
    """Print a greeting for the given name."""
    greeting = f"Hello, {args.name}!"
    if args.upper:
        greeting = greeting.upper()
    print(greeting)
    return 0


def main(argv=None):
    """Parse arguments and dispatch to the chosen subcommand."""
    parser = argparse.ArgumentParser(description="Greet a name from the command line.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    hello = subparsers.add_parser("hello", help="Print a greeting for a name.")
    hello.add_argument("name", help="Name to greet.")
    hello.add_argument("--upper", action="store_true", help="Uppercase the greeting.")
    hello.set_defaults(func=cmd_hello)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
