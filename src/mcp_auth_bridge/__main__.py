from .config import settings
from .server import build_server


def main():
    server = build_server()
    server.run(transport="http", host=settings.host, port=settings.port)


if __name__ == "__main__":
    main()