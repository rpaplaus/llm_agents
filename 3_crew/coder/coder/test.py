total = 0
for i in range(10000):
    term = 1 / (2 * i + 1)
    if i % 2 == 0:
        total += term  # Add term for even index
    else:
        total -= term  # Subtract term for odd index
total *= 4
print(total)