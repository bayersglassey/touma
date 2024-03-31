from random import randint


points = 0

while True:
    x = randint(0, 13)
    y = randint(0, 13)
    z = x * y
    while True:
        print(f"What is {x} * {y}?")
        ans = input("> ")
        try:
            ans = int(ans)
            break
        except Exception:
            print("That's not a number!")
            continue
    if ans == z:
        print("PING POOONG!")
        points += 1
        print(f"Now you have {points} points!")
        if points % 5 == 0:
            print("  HOORAY TOUMA! KEEP GOING! :)")
    else:
        print("BU BUUUUU")
        print(f"The correct answer was {z}!")
