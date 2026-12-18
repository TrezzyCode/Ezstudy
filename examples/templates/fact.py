def fact(n):
    if n <= 1:
        return 1
    rest = fact(n - 1)
    return n * rest
