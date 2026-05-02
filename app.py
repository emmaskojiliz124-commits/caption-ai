from direct.showbase.ShowBase import ShowBase
from panda3d.core import Vec3, TextNode
from direct.task import Task
from direct.gui.OnscreenText import OnscreenText
import random
import sys

class FPSGame(ShowBase):
    def __init__(self):
        ShowBase.__init__(self)

        # Disable default camera controls
        self.disableMouse()

        # --------- Player setup ---------
        self.player = self.loader.loadModel("models/box")  # simple cube for player
        self.player.reparentTo(self.render)
        self.player.setScale(1, 1, 2)
        self.player.setPos(0, 0, 1)

        self.camera.setPos(0, -10, 3)
        self.camera.lookAt(self.player)

        self.speed = 10
        self.health = 10
        self.score = 0

        # --------- Enemies setup ---------
        self.enemies = []
        for _ in range(5):
            self.spawn_enemy()

        # --------- Bullets ---------
        self.bullets = []

        # --------- Score & Health ---------
        self.score_text = OnscreenText(text=f"Score: {self.score}", pos=(-1.2, 0.9), scale=0.07, fg=(1,1,1,1), align=TextNode.ALeft)
        self.health_text = OnscreenText(text=f"Health: {self.health}", pos=(-1.2, 0.8), scale=0.07, fg=(1,0,0,1), align=TextNode.ALeft)

        # --------- Controls ---------
        self.key_map = {"w":False,"s":False,"a":False,"d":False,"mouse1":False}
        self.accept("w", self.update_key, ["w", True])
        self.accept("w-up", self.update_key, ["w", False])
        self.accept("s", self.update_key, ["s", True])
        self.accept("s-up", self.update_key, ["s", False])
        self.accept("a", self.update_key, ["a", True])
        self.accept("a-up", self.update_key, ["a", False])
        self.accept("d", self.update_key, ["d", True])
        self.accept("d-up", self.update_key, ["d", False])
        self.accept("mouse1", self.update_key, ["mouse1", True])
        self.accept("escape", sys.exit)

        # --------- Game Loop ---------
        self.taskMgr.add(self.update, "update")

    # Update key map
    def update_key(self, key, value):
        self.key_map[key] = value

    # Spawn enemy
    def spawn_enemy(self):
        enemy = self.loader.loadModel("models/box")
        enemy.reparentTo(self.render)
        enemy.setScale(1,1,2)
        enemy.setPos(random.randint(-10,10), random.randint(-10,10), 1)
        enemy.health = 3
        self.enemies.append(enemy)

    # Shoot bullet
    def shoot(self):
        bullet = self.loader.loadModel("models/sphere")
        bullet.reparentTo(self.render)
        bullet.setScale(0.2)
        bullet.setPos(self.player.getPos() + Vec3(0,0,1))
        bullet.forward = self.player.getQuat().getForward()
        self.bullets.append(bullet)

    # Update loop
    def update(self, task):
        dt = globalClock.getDt()

        # --------- Player Movement ---------
        move = Vec3(0,0,0)
        if self.key_map["w"]:
            move.y += self.speed * dt
        if self.key_map["s"]:
            move.y -= self.speed * dt
        if self.key_map["a"]:
            move.x -= self.speed * dt
        if self.key_map["d"]:
            move.x += self.speed * dt
        self.player.setPos(self.player.getPos() + move)
        self.camera.setPos(self.player.getX(), self.player.getY()-10, self.player.getZ()+3)
        self.camera.lookAt(self.player)

        # --------- Shooting ---------
        if self.key_map["mouse1"]:
            self.shoot()
            self.key_map["mouse1"] = False

        # --------- Bullets movement & collision ---------
        for bullet in self.bullets[:]:
            bullet.setPos(bullet.getPos() + bullet.forward*dt*30)
            for enemy in self.enemies[:]:
                if (bullet.getPos() - enemy.getPos()).length() < 1:
                    enemy.health -=1
                    self.bullets.remove(bullet)
                    bullet.removeNode()
                    if enemy.health <= 0:
                        self.enemies.remove(enemy)
                        enemy.removeNode()
                        self.score += 1
                        self.score_text.setText(f"Score: {self.score}")
                    break

        # --------- Simple Enemy AI ---------
        for enemy in self.enemies:
            enemy.setPos(enemy.getX() + random.uniform(-1,1)*dt, enemy.getY() + random.uniform(-1,1)*dt, 1)

        return Task.cont

# ---------- Run Game ----------
game = FPSGame()
game.run()
