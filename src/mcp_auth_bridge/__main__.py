from .server import build_server


def main():
    server = build_server()
    server.run(transport="http", host="localhost", port=8000)


if __name__ == "__main__":
    main()