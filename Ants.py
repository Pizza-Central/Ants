#Ants
#also my battle cats seed: 1362461804


#imports
import pygame
import sys
import random
import math

#initialize pygame
pygame.init()

#ants
pygame.display.set_caption("Ants")

#variable setup
screenWidth = 1800
screenHeight = 1000
tileSize = 64
gridWidth = 18000 // tileSize
gridHeight = 10000 // tileSize
clock = pygame.time.Clock()
screen = pygame.display.set_mode((screenWidth, screenHeight), vsync = 1)
play = True
isDragging = False
lastMouseX = 0
lastMouseY = 0
screenRect = pygame.Rect(0, 0, 18000, 10000)
antHill = pygame.image.load("anthill.png").convert_alpha()
screenMove = True
antHillInventory = []
points = 0

#create a new tile
def createTile(baseColor, roughness = 15):

        #define surface and pixels
    surface = pygame.Surface((tileSize, tileSize))
    pixelArray = pygame.PixelArray(surface)

    #edit tile loop
    for x in range(tileSize):
        for y in range(tileSize):
            offset = random.randint(-roughness, roughness)
            r = max(0, min(255, baseColor[0] + offset))
            g = max(0, min(255, baseColor[1] + offset))
            b = max(0, min(255, baseColor[2] + offset))
            pixelArray[x, y] = (r, g, b)

    #end function
    del pixelArray
    return surface

#tile types
tileLibrary = {
    "rock": createTile((105, 105, 105), 20),
    "dirt": createTile((123, 63, 0), 12),
    "sand": createTile((165, 112, 60), 8)
}

#set up the world
worldGrid = []
for y in range(gridHeight):
    row = []
    for x in range(gridWidth):
        roll = random.randint(0, 100)
        if roll < 15:
            row.append("rock")
        elif roll < 30:
            row.append("sand")
        else:
            row.append("dirt")
    worldGrid.append(row)

#camera variables
cameraX = 0  
cameraY = 0  
zoom = 1.0
zoomMax = 10.0
zoomMin = max(screenWidth / 18000, screenHeight / 10000)

#ants
ants = pygame.sprite.Group()

#foods
foods = pygame.sprite.Group()


#ant class
class Ant(pygame.sprite.Sprite):
    def __init__(self, x, y, direction = 0, power = 1):
        super().__init__()
        self.x = x
        self.y = y
        self.direction = direction
        self.speed = 0.5
        self.state = "search"
        self.inventory = []
        self.targetX = None
        self.targetY = None
        self.targetSprite = None
        self.originalImage = pygame.image.load("ant.png").convert_alpha()
        self.image = self.originalImage
        self.rect = self.image.get_rect()
        self.timer = 0
        self.power = power
        ants.add(self)
    def update(self):
        self.rect = self.image.get_rect()

        if self.rect.top <= 0:
            self.direction += random.randint(170, 190)
        if self.rect.left <= 0:
                self.direction += random.randint(170, 190)
        if self.rect.right >= 18000:
            self.direction += random.randint(170, 190)
        if self.rect.bottom >= 10000:
            self.direction += random.randint(170, 190)
        

        angleRadians = math.radians(self.direction)

        if self.state == "search":
            self.timer += (random.randint(0, 1000))/100
            if self.timer >= 1000:
                self.direction = random.randint(0, 360)
                self.timer = 0

            self.x += math.cos(angleRadians) * self.speed
            self.y -= math.sin(angleRadians) * self.speed

        for sprite in foods:
            if (sprite.hitbox).collidepoint(self.x, self.y):
                self.state = "collect"
                self.targetX = sprite.rect.centerx
                self.targetY = sprite.rect.centery
                self.targetSprite = sprite


        if self.state == "collect":
            self.vector = pygame.math.Vector2(self.x, self.y)
            self.target = pygame.math.Vector2(self.targetX, self.targetY)
            self.direction = ((self.target - self.vector).as_polar())[1]

            angleRadians = math.radians(self.direction)

            self.x += (math.cos(angleRadians) + random.randint(-2, 2)) * self.speed * 0.5
            self.y += (math.sin(angleRadians) + random.randint(-2, 2)) * self.speed * 0.5
            self.targetSprite.breakDown(self.power)


            if self.targetSprite.stage > 4:
                self.state = "deposit"
                self.targetSprite = None
                self.targetX = None
                self.targetY = None
                self.inventory.append(sprite.type)
        if self.state == "deposit":
            self.vector = (self.x, self.y)
            self.target = (150, 150)
            self.directionVectorX = self.target[0] - self.vector[0]
            self.directionVectorY = self.target[1] - self.vector[1]
            self.direction = (math.degrees(math.atan2((self.directionVectorY), (self.directionVectorX))))
            angleRadians = math.radians(self.direction)
            self.x += math.cos(angleRadians) * self.speed
            self.y += math.sin(angleRadians) * self.speed 

            if self.rect.collidepoint(150, 150):
                for i in range(len(self.inventory)):
                    antHillInventory.append(self.inventory[0])
                    self.inventory.pop(0)
                self.state = "search"
                    



        self.image = pygame.transform.rotate(self.originalImage, self.direction)
        self.rect = self.image.get_rect()
        self.rect.center = (int(self.x), int(self.y))

        self.rect.clamp_ip(screenRect)

        if not self.rect.centerx == int(self.x):
            self.x = float(self.rect.centerx)
        if not self.rect.centery == int(self.y):
            self.y = float(self.rect.centery)






        

#anthill class
class Anthill(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.x = x
        self.y = y

#food class
class Food(pygame.sprite.Sprite):
    def __init__(self, x, y, type):
            super().__init__()
            self.x = x
            self.y = y
            self.type = type
            self.image = pygame.image.load(self.type+".png").convert_alpha()
            self.durability = random.randint(2000, 5000)
            self.stage = 0
            foods.add(self)
            if self.type == "Apple":
                self.hitbox = pygame.Rect(self.x - 2, self.y + 5, 10, 10)
                self.scaleFactor = 0.8
            if self.type == "Banana":
                self.hitbox = pygame.Rect(self.x - 7, self.y + 5, 10, 10)
                self.scaleFactor = 0.5
            if self.type == "Cherry":
                self.hitbox = pygame.Rect(self.x - 7, self.y + 5, 10, 10)
                self.scaleFactor = 0.9
            self.rect = self.hitbox
    def breakDown(self, amount):
        
        self.rect = self.hitbox
        self.durability -= amount
        if self.stage > 4:
            self.kill()
        else:   
            if self.durability <= 0:
                self.durability = random.randint(2000, 5000)
                if 0 < self.stage < 6:
                    self.image = pygame.image.load(f"{self.type}Rot{self.stage}.png").convert_alpha()
                self.stage += 1

    

for i in range(500):
    randomAngle = random.randint(0, 360)
    Ant(100, 100, direction=randomAngle)

mainHill = Anthill(100, 100)

for i in range(50):
    randomCoords = random.randint(0, 500)
    randomCoords1 = random.randint(0, 500)
    Food(randomCoords, randomCoords1,"Apple")
for i in range(50):
    randomCoords = random.randint(0, 500)
    randomCoords1 = random.randint(0, 500)
    Food(randomCoords, randomCoords1,"Banana")
for i in range(50):
    randomCoords = random.randint(0, 500)
    randomCoords1 = random.randint(0, 500)
    Food(randomCoords, randomCoords1,"Cherry")

#game loop
while True:

    #gameplay
    while play:

        #mouse
        mouseCoords = pygame.mouse.get_pos()

        #get key events
        for event in pygame.event.get():

            #quit function
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            #zoom function
            elif event.type == pygame.MOUSEWHEEL:
                mouseX, mouseY = pygame.mouse.get_pos()
                worldMouseX = cameraX + (mouseX / zoom)
                worldMouseY = cameraY + (mouseY / zoom)

                zoom += (event.y * 0.3)
                zoom = max(zoomMin, min(zoomMax, zoom))

                cameraX = worldMouseX - (mouseX / zoom)
                cameraY = worldMouseY - (mouseY / zoom)

            #keys pressed
            elif event.type == pygame.KEYDOWN:

                #pause function
                if event.key == pygame.K_p:
                    play = False
                    break

            #mouse button pressed
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    isDragging = True
                    lastMouseX, lastMouseY = event.pos
                    screenMove = True

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    isDragging = False

            #mouse moving
            elif event.type == pygame.MOUSEMOTION:

                currentX, currentY = event.pos

                if isDragging:

                    changeX = currentX - lastMouseX
                    changeY = currentY - lastMouseY

                    if screenMove:
                        cameraX -= changeX / zoom
                        cameraY -= changeY / zoom

                lastMouseX = currentX
                lastMouseY = currentY
                   

        #ants do ant things
        ants.update()

        #set camera
        maxCamX = 18000 - (screenWidth / zoom)
        maxCamY = 10000 - (screenHeight / zoom)
        cameraX = max(0.0, min(maxCamX, cameraX))
        cameraY = max(0.0, min(maxCamY, cameraY))

        #clear screen
        screen.fill((0, 0, 0))

        #define camera zoom
        startTileX = max(0, int(cameraX // tileSize))
        endTileX = min(gridWidth, int((cameraX + (screenWidth / zoom)) // tileSize) + 1)
        startTileY = max(0, int(cameraY // tileSize))
        endTileY = min(gridHeight, int((cameraY + (screenHeight / zoom)) // tileSize) + 1)

        #use camera zoom to change the screen
        scaledSize = math.ceil(tileSize * zoom)

        #blit all tiles
        for i in range(startTileY, endTileY):
            for j in range(startTileX, endTileX):
                tileType = worldGrid[i][j]
                tileSurface = tileLibrary[tileType]
                if scaledSize > 0:
                    scaledTile = pygame.transform.scale(tileSurface, (scaledSize, scaledSize))
                    screenX = int(math.floor((j * tileSize - cameraX) * zoom))
                    screenY = int(math.floor((i * tileSize - cameraY) * zoom))
                    screen.blit(scaledTile, (screenX, screenY))


        #draw anthill
        scaledAntHill = pygame.transform.scale(antHill, (scaledSize * 2, scaledSize * 2))
        screenX = int(math.floor((mainHill.x - cameraX) * zoom))
        screenY = int(math.floor((mainHill.y - cameraY) * zoom))
        screen.blit(scaledAntHill, (screenX, screenY))


        for food in foods:
            foodScaledSize = int(32 * zoom)
            if foodScaledSize > 0:
                scaledFoodImg = pygame.transform.scale(food.image, (foodScaledSize * food.scaleFactor, foodScaledSize))
                screenX = int(math.floor((food.x - cameraX) * zoom))
                screenY = int(math.floor((food.y - cameraY) * zoom))
                screen.blit(scaledFoodImg, (screenX, screenY))

        font = pygame.font.SysFont("Segoe Print", 20)
        pause = font.render(f"points: {str(points)}", True, (0, 0, 0))
        textRect = pause.get_rect()
        textRect.center = (screenWidth // 1.1, screenHeight // 7)
        screen.blit(pause, textRect)



        #draw ants
        for ant in ants:
            antScaledSize = int(10 * zoom)
            
            if antScaledSize > 0:
                scaledAntImg = pygame.transform.scale(ant.image, (antScaledSize, antScaledSize))
                screenX = int(math.floor((ant.x - cameraX) * zoom))
                screenY = int(math.floor((ant.y - cameraY) * zoom))
                screen.blit(scaledAntImg, (screenX, screenY))


        points = len(antHillInventory)



        #update
        pygame.display.flip()
        clock.tick(60)

    #pause
    while not play:

        #get key events
        for event in pygame.event.get():

            #quit function
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            #keys pressed
            elif event.type == pygame.KEYDOWN:

                #pause function
                if event.key == pygame.K_p:
                    play = True
                    break

        #fill screen
        screen.fill((0, 0, 0))

        #blit all tiles
        for i in range(startTileY, endTileY):
            for j in range(startTileX, endTileX):
                tileType = worldGrid[i][j]
                tileSurface = tileLibrary[tileType]
                if scaledSize > 0:
                    scaledTile = pygame.transform.scale(tileSurface, (scaledSize, scaledSize))
                    screenX = int(math.floor((j * tileSize - cameraX) * zoom))
                    screenY = int(math.floor((i * tileSize - cameraY) * zoom))
                    screen.blit(scaledTile, (screenX, screenY))

        #pause gray out
        pauseRect = pygame.Surface((1800, 1000), pygame.SRCALPHA)
        pauseRect.fill((150, 150, 150))
        pauseRect.set_alpha(128)
        screen.blit(pauseRect, (0, 0))

        #set up text
        font = pygame.font.SysFont("Segoe Print", 48)
        pause = font.render("Pause", True, (0, 0, 0))
        textRect = pause.get_rect()
        textRect.center = (screenWidth // 2, screenHeight // 2)
        screen.blit(pause, textRect)
        font = pygame.font.SysFont("Segoe Print", 20)
        pauseInstructions = font.render("(Press [P] to Unpause)", True, (0, 0, 0))
        textRect = pauseInstructions.get_rect()
        textRect.center = (screenWidth // 2, screenHeight // 2 + 50)
        screen.blit(pauseInstructions, textRect)

        #update
        pygame.display.flip()
        clock.tick(60)
