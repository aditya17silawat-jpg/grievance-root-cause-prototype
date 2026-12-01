for brick in bricks[:]:
    if ball.colliderect(brick):
        brick.remove(brick)
        ball_speed[1] = -ball_speed[1]
        screen.fill(white)

    pygame.draw.rect(screen, blue, paddle)
    pygame.draw.ellipse(screen, red,
for brick in bricks:
    pygame.draw.rect(screen, (0, 200, 0), brick)
    pygame.display.flip()
    clock.tick(60)
pygame.display.set_caption("Simple Brick Breaker ")

white = (255, 255, 255)
blue = (0, 0, 255)
red = (255, 0, 0)

paddle = pygame.Rect(350, 550, 100, 10)

Bricks = []
for i in range(5):
    for j in range(8):
        Brick = pygame.Rect(j*100+10,i*40+10,80,30)
        Bricks.append(Brick)

        clock = pygame.time.clock()

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()

                    keys = pygame.key.get_pressed()

                    if keys[pygame.key.K_LEFT]:
                        paddle.x -= 6
                        if keys[pygame.K_RIGHT]:
                            paddle.x += 6

                    ball.x += ball_speed[0]
                    ball.y += ball_speed[1]

                    if ball.left <= 0 or ball.right >= width:
                        ball_speed[0] = -ball_speed[0]
                        if ball.top <= 0:
                            ball_speed[1] = -ball_speed[1]
                            if ball.colliderect(paddle):
                                ball_speed[1] = -ball_speed[1]

