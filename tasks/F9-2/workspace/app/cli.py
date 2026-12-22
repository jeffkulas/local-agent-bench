import sys

from app.users import get_user as lookup


def main(argv):
    if argv[:1] == ["show"]:
        print(lookup(int(argv[1]))["name"])


if __name__ == "__main__":
    main(sys.argv[1:])
