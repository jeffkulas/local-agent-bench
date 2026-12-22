import sys


def convert(src, dst):
    with open(src) as f, open(dst, "w") as out:
        out.write("date,fahrenheit\n")
        for line in f:
            date, c = line.strip().split(",")
            out.write(f"{date},{float(c) * 9 / 5 + 32:.1f}\n")


if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[2])
