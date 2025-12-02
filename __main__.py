import sys

from pulumi.provider.experimental.server import main as server_main
from prandom import RandomProvider, VERSION

def main():
    """
    Entry point for the provider.
    """
    provider = RandomProvider()
    server_main(sys.argv, VERSION, provider)

if __name__ == "__main__":
    main()