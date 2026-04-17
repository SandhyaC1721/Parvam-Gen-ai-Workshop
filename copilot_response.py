def is_prime(n):
    """Check if a number is prime"""
    if n <= 1:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    for i in range(3, int(n**0.5) + 1, 2):
        if n % i == 0:
            return False
    return True


def get_primes(limit):
    """Return all prime numbers up to a given limit"""
    return [num for num in range(2, limit + 1) if is_prime(num)]


# Example usage
limit = int(input("Enter a number: "))
primes = get_primes(limit)

if primes:
    print(f"Prime numbers up to {limit} are: {primes}")
else:
    print(f"No prime numbers found up to {limit}.")
