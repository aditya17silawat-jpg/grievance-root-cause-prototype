import random


def start_game():
    print("---number pehchano game mein swagat hi--")

    secret_number = random.randint(1, 100)
    koshish = 0
    jeet = False
    print("maine 1 se 100 ke beech ek number socha hai. lya aap use bata sakte hain?")

    while not jeet:
         try:
             guess = int(input("aapna guess likhiye:"))
             koshish += 1

             if guess < secret_number:
                 print("thoda bada number try karein!(too low)")
             elif guess > secret_number:
                 print("thoda chhota number try karein!(too high)")
             else:
              print(f"badhai ho! aapne {koshish}koshishon mein pechan liya!")
              jeet = True
         except ValueError:
             print("galti! Sirf number likhiye (jaise:10, 25, 50)")


if __name__ =="__main__":
    start_game()







































































