"""
Name: Sebastian Soukhaphanith
Last updated: 9and t/06/2026
Description: A short choose-your-own-adventure game. The player picks a name and a
specialty (Warrior or Mage), then makes choices to rescue Ally the Golden Gator from
the Spartans. Choices change the player's health and mana, and lead to different endings.
"""

def adventure():
    """ This function runs one session of a choose your own adventure.
        Arguments: None
        Returns: 1 if the player wins (ends the game loop),
                 0 if the player loses (the adventure starts over)
    """

    print()

    print("Welcome, worthy adventurer, to The Swamp,")
    print("home to Ally the Golden Gator and sourdough bread!")

    print()

    player_name, player_class = create_player()

    print()

    # create_player() only returns "Warrior" or "Mage", so an else is enough here
    if player_class == "Warrior":
        health = 100
        mana = 50
        print("A brave warrior, ready to confront any challenge.")
    else:
        health = 50
        mana = 100
        print("A cunning mage, capable of outwitting the strongest foe.")

    print()

    print("Here are your beginning stats:")
    print("Health: {}".format(health))
    print("Mana: {}".format(mana))

    print()

    print(player_name, "your quest is to rescue Ally from the Spartans")
    print("who hold her captive.")
    print("Let us begin...")

    print()

    # Decision point 1: choose a path
    path = input("You reach a fork in the path. Do you take the [Bridge] or the [Bog]? ").strip().lower()

    if path == "bridge":
        # The bridge is guarded, so the player gets hurt
        health -= 30
        print("A Spartan guard ambushes you on the bridge! You fight him off, but lose 30 health.")
    elif path == "bog":
        # The bog hides a helpful item
        health += 20
        print("Deep in the bog, you find a fresh loaf of sourdough bread and gain 20 health!")
    else:
        # Any other answer wastes time and costs a little health
        health -= 10
        print("You hesitate too long, and a swarm of swamp mosquitoes bites you. You lose 10 health.")

    print("Health: {}  |  Mana: {}".format(health, mana))

    print()

    # Decision point 2: how to rescue Ally
    print("You arrive at the Spartan camp, where Ally is tied up in the center.")
    plan = input("Do you [Fight] the Spartans or [Sneak] in with magic? ").strip().lower()

    print()

    if plan == "fight":
        # Fighting needs plenty of health
        if health >= 70:
            print("You charge in and defeat the Spartans in an epic battle!")
            print("You free Ally, and the two of you share a victory loaf of sourdough.")
            print("Congratulations,", player_name + ", you win!")
            return 1
        else:
            print("You are too weak from your journey, and the Spartans overpower you.")
            print("Game over... but every great hero gets another chance. Try again!")
            return 0
    elif plan == "sneak":
        # Sneaking costs mana for an invisibility spell
        if mana >= 60:
            mana -= 60
            print("You cast an invisibility spell (60 mana) and slip past the guards.")
            print("Mana left: {}".format(mana))
            print("You quietly untie Ally and escape into the swamp. You win,", player_name + "!")
            return 1
        else:
            print("You don't have enough mana for the spell. A Spartan spots you right away!")
            print("Game over... Try again!")
            return 0
    else:
        print("While you wait, the Spartans spot you and chase you out of the swamp.")
        print("Game over... Try again!")
        return 0


def create_player():
    """ Prompts the user for their name and class.
        Arguments: None
        Returns:
            - player_name (string): Name of the player
            - player_class (string): Class of the player
    """

    player_name = input("Before we begin, what should I call you? ")
    player_class = input("What is your specialty? [Warrior / Mage] ")

    # Re-prompt until the input matches "Warrior" or "Mage"
    while player_class != "Warrior" and player_class != "Mage":
        print("Invalid specialty choice! Please select either 'Warrior' or 'Mage'.")
        player_class = input("What is your specialty? [Warrior / Mage] ")

    return player_name, player_class

win = 0
while win == 0:
    win = adventure()