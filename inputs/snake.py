import sys

if len(sys.argv) < 3:
    sys.exit(-1)

m = int(sys.argv[1])
n = int(sys.argv[2])


def rotated_snake(m, n, r):
    snake = []
    for j in range(n):
        for i in range(m):
            if j % 2 == 0:
                x = i
            else:
                x = m - 1 - i
            y = j
            snake.append([x, y])

    r %= len(snake)
    return snake[r:] + snake[:r]


s1 = rotated_snake(m, n, 0)[:-1]
s2 = rotated_snake(m, n, m // 2)[:-1]

print(m, n)
print(len(s1))
for (x1, y1), (x2, y2) in zip(s1, s2):
    print(f"{x1} {y1} {x2} {y2}")
