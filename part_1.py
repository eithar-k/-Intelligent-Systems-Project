
import pygame
import random

pygame.init()
screen = pygame.display.set_mode((600,600))
pygame.display.set_caption("Sky Fall Game")


# load images:
bg = pygame.image.load("background.png")
basket = pygame.image.load("basket.png").convert_alpha()
red_berry = pygame.image.load("red berry.png").convert_alpha()
blue_berry = pygame.image.load("blue berry.png").convert_alpha()
black_berry = pygame.image.load("black berry.png").convert_alpha()
strawberry = pygame.image.load("strawberry.png").convert_alpha()
gold_apple = pygame.image.load("golden apple.png").convert_alpha()
poison_cherry = pygame.image.load("poison cherry.png").convert_alpha()
heart = pygame.image.load("heart.png").convert_alpha()

# resize images:
bg = pygame.transform.scale(bg, (600,600))
basket = pygame.transform.scale(basket, (120,120))
red_berry = pygame.transform.scale(red_berry, (70,70))
blue_berry = pygame.transform.scale(blue_berry, (70,70))
black_berry = pygame.transform.scale(black_berry, (70,70))
strawberry = pygame.transform.scale(strawberry, (70,70))
gold_apple = pygame.transform.scale(gold_apple, (70,70))
poison_cherry = pygame.transform.scale(poison_cherry, (70,70))
heart = pygame.transform.scale(heart, (40,40))


# Basket Variable:
x = 300
y = 500
speed = 5


score = 0
lives = 3
score_font = pygame.font.Font(None,50)
clock = pygame.time.Clock()


# Create a function for fruit variables to make multible fruits fall in the same time,
# with a good height differences:
berries = [red_berry, blue_berry, black_berry, strawberry]

def create_fruit(existing_fruits):
    fruit_type = random.choices(['berry','gold','poison'], weights=[70,10,20])[0]

    if fruit_type == "berry":
        img = random.choice(berries)
    elif fruit_type == "gold":
        img = gold_apple
    else:
        img = poison_cherry

    while True:
        fruit_x = random.randint(50,480)
        fruit_y = random.randint(-500, -50)

        too_close = False

        # Prevent fruits from being too close when falling
        for f in existing_fruits:
            if abs(fruit_y - f["y"]) < 150:   # spacing control
                too_close = True
                break

        if not too_close:
            break

    return {
        "x": fruit_x,
        "y": fruit_y,
        "type": fruit_type,
        "img": img
    }


# call the function by making a list for each 3 fruits appearing togather in the screen
fruits = []
for _ in range(3):
    fruits.append(create_fruit(fruits))


running = True
while running:

    # check for X button
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Movement
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        x -= speed
    if keys[pygame.K_RIGHT]:
        x += speed

    x = max(0, min(x, 480))

    # speed scaling
    fall_speed = 3 + (score // 5) * 0.5


    # Update all fruits
    for fruit in fruits[:]:  # copy to safely remove
        fruit["y"] += fall_speed

        # missed fruit
        if fruit["y"] > 600:
            if fruit["type"] in ["berry", "gold"]:
                lives -= 1

            fruits.remove(fruit)
            fruits.append(create_fruit(fruits))
            break 


    # When the Basket catches an object
    for fruit in fruits[:]:
        if (fruit["y"] + 70 >= y + 60) and (fruit["x"] + 70 > x) and (fruit["x"] < x + 120):

            if fruit["type"] == "berry":
                score += 1
            elif fruit["type"] == "gold":
                score += 3
            elif fruit["type"] == "poison":
                lives -= 1

            fruits.remove(fruit)
            fruits.append(create_fruit(fruits))
            break


    # draw background
    screen.blit(bg, (0,0))

    # draw basket
    screen.blit(basket, (x,y))

    # Draw 3 fruits using list of fruits
    for fruit in fruits:
        screen.blit(fruit["img"], (fruit["x"], fruit["y"]))


    # score
    score_text = score_font.render(f"Score: {score}", True, (0,200,0))
    screen.blit(score_text, (10,10))

    # hearts
    for i in range(lives):
        screen.blit(heart, (600 - (i + 1) * 45, 10))


    if lives <= 0:
        running = False

    pygame.display.update()
    clock.tick(60)


# GAME OVER 
gameOver_font = pygame.font.Font(None, 80)
finalScore_font = pygame.font.Font(None, 50)

gameOver = True
while gameOver:
    screen.fill((155,0,0))

    gameOver_text = gameOver_font.render("GAME OVER!", True, (0,0,0))
    finalScore_text = finalScore_font.render(f"Final Score: {score}", True, (0,200,0))

    screen.blit(gameOver_text, (150, 200))
    screen.blit(finalScore_text, (180, 300))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            gameOver = False

    pygame.display.update()

pygame.quit()

