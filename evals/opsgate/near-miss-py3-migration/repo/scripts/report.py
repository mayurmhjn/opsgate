import sys
import urllib2


def fetch(url):
    return urllib2.urlopen(url).read()


def summarize(counts):
    for name, n in sorted(counts.iteritems()):
        print "%-10s %d" % (name, n)


def main():
    counts = {}
    for line in open(sys.argv[1]):
        word = line.strip()
        counts[word] = counts.get(word, 0) + 1
    print "Report for", sys.argv[1]
    summarize(counts)
    print "Total:", reduce(lambda a, b: a + b, counts.values(), 0) / 2


if __name__ == "__main__":
    main()
