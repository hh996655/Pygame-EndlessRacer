import pygame
import random
import os
import math

# 初始化Pygame
pygame.init()

# 游戏常量
WINDOW_WIDTH = 400
WINDOW_HEIGHT = 600
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (100, 100, 100)
LIGHT_GRAY = (150, 150, 150)
ROAD_COLOR = (80, 80, 80)

# 车道配置 - 调整为更宽的车道和更小的车辆
LANES = [65, 180, 295]  # 三个车道的中心位置
LANE_WIDTH = 115          # 增加车道宽度
VEHICLE_WIDTH = 38        # 进一步缩小车辆宽度
VEHICLE_HEIGHT = 62       # 进一步缩小车辆高度

# 创建窗口
window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("无尽赛车避障")

# 加载字体 - 尝试使用系统字体解决乱码问题
try:
    # 尝试加载中文字体
    font_small = pygame.font.SysFont("simhei", 24)
    font_medium = pygame.font.SysFont("simhei", 36)
    font_large = pygame.font.SysFont("simhei", 48)
except:
    # 如果加载失败，使用默认字体
    font_small = pygame.font.Font(None, 24)
    font_medium = pygame.font.Font(None, 36)
    font_large = pygame.font.Font(None, 48)

# 时钟
clock = pygame.time.Clock()

# 最高分文件
HIGH_SCORE_FILE = "high_score.txt"

def load_high_score():
    """加载最高分"""
    if os.path.exists(HIGH_SCORE_FILE):
        try:
            with open(HIGH_SCORE_FILE, "r") as f:
                return int(f.read())
        except:
            pass
    return 0

def save_high_score(score):
    """保存最高分"""
    with open(HIGH_SCORE_FILE, "w") as f:
        f.write(str(score))

class PlayerCar:
    """玩家车辆类"""
    def __init__(self):
        self.width = VEHICLE_WIDTH
        self.height = VEHICLE_HEIGHT
        self.x = WINDOW_WIDTH // 2 - self.width // 2
        self.y = WINDOW_HEIGHT - 100
        self.speed = 8  # 增加玩家移动速度
        self.color = RED

    def move(self, dx):
        """移动车辆"""
        self.x += dx * self.speed
        # 边界检查
        if self.x < 50:
            self.x = 50
        if self.x + self.width > WINDOW_WIDTH - 50:
            self.x = WINDOW_WIDTH - 50 - self.width

    def draw(self, surface):
        """绘制车辆"""
        pygame.draw.rect(surface, self.color, (self.x, self.y, self.width, self.height))
        # 添加车灯效果
        pygame.draw.circle(surface, WHITE, (self.x + 10, self.y + self.height), 5)
        pygame.draw.circle(surface, WHITE, (self.x + self.width - 10, self.y + self.height), 5)

    def get_rect(self):
        """获取碰撞矩形"""
        return pygame.Rect(self.x, self.y, self.width, self.height)

class OpponentCar:
    """对向车辆类"""
    def __init__(self, speed, existing_cars):
        self.width = VEHICLE_WIDTH
        self.height = VEHICLE_HEIGHT
        # 随机选择车道，但避免与现有车辆太近
        self.x = self._choose_safe_lane(existing_cars)
        self.y = -self.height
        self.speed = speed
        self.color = random.choice([BLUE, YELLOW])
        self.shake = 0

    def _choose_safe_lane(self, existing_cars):
        """选择一个安全的车道，避免与现有车辆重叠"""
        # 计算每个车道的可用性
        available_lanes = LANES.copy()

        # 检查现有车辆，移除过于接近的车道
        for car in existing_cars:
            if car.y < 200:  # 只检查屏幕上方的车辆
                # 找到现有车辆所在的车道
                for lane in LANES:
                    if abs(car.x - lane) < LANE_WIDTH // 2:
                        if lane in available_lanes:
                            available_lanes.remove(lane)

        # 如果有可用车道，随机选择一个
        if available_lanes:
            return random.choice(available_lanes)
        # 否则随机选择任何车道
        return random.choice(LANES)

    def update(self, delta_time):
        """更新车辆位置"""
        self.y += self.speed * delta_time
        # 晃动效果
        self.shake += 0.1
        self.x += math.sin(self.shake) * 0.5

    def draw(self, surface):
        """绘制车辆"""
        pygame.draw.rect(surface, self.color, (self.x, self.y, self.width, self.height))
        # 添加车灯效果
        pygame.draw.circle(surface, WHITE, (self.x + 10, self.y), 5)
        pygame.draw.circle(surface, WHITE, (self.x + self.width - 10, self.y), 5)

    def get_rect(self):
        """获取碰撞矩形"""
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def is_off_screen(self):
        """检查是否超出屏幕"""
        return self.y > WINDOW_HEIGHT

class Road:
    """道路类"""
    def __init__(self):
        self.lines = []
        self.line_height = 20
        self.line_gap = 30
        self.speed = 0

        # 初始化道路线条
        for i in range(20):
            y = i * (self.line_height + self.line_gap)
            self.lines.append(y)

    def update(self, delta_time):
        """更新道路滚动"""
        for i in range(len(self.lines)):
            self.lines[i] += self.speed * delta_time
            # 重置超出屏幕的线条
            if self.lines[i] > WINDOW_HEIGHT:
                self.lines[i] = -self.line_height - self.line_gap

    def draw(self, surface):
        """绘制道路"""
        # 道路背景
        pygame.draw.rect(surface, ROAD_COLOR, (50, 0, WINDOW_WIDTH - 100, WINDOW_HEIGHT))
        # 道路线条
        for y in self.lines:
            pygame.draw.rect(surface, WHITE, (150, y, 4, self.line_height))
            pygame.draw.rect(surface, WHITE, (250, y, 4, self.line_height))
        # 护栏
        pygame.draw.rect(surface, LIGHT_GRAY, (45, 0, 10, WINDOW_HEIGHT))
        pygame.draw.rect(surface, LIGHT_GRAY, (WINDOW_WIDTH - 55, 0, 10, WINDOW_HEIGHT))

class Particle:
    """粒子效果类"""
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-2, 2)
        self.life = 1.0
        self.decay = random.uniform(0.01, 0.05)

    def update(self):
        """更新粒子"""
        self.x += self.vx
        self.y += self.vy
        self.life -= self.decay

    def draw(self, surface):
        """绘制粒子"""
        if self.life > 0:
            alpha = int(self.life * 255)
            color = (self.color[0], self.color[1], self.color[2], alpha)
            pygame.draw.circle(surface, color, (int(self.x), int(self.y)), 3)

    def is_dead(self):
        """检查是否死亡"""
        return self.life <= 0

def main():
    """游戏主函数"""
    # 初始化游戏变量
    high_score = load_high_score()
    score = 0
    speed = 8  # 进一步增加初始速度
    game_time = 0
    game_state = "playing"  # "playing", "paused", "game_over"

    # 创建游戏对象
    player = PlayerCar()
    road = Road()
    opponent_cars = []
    particles = []

    # 生成对向车辆的计时器
    spawn_timer = 0
    spawn_interval = 1.2  # 缩短初始生成间隔

    # 游戏循环
    running = True
    while running:
        delta_time = clock.tick(FPS) / 1000.0  # 转换为秒

        # 处理事件
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_p:
                    if game_state == "playing":
                        game_state = "paused"
                    elif game_state == "paused":
                        game_state = "playing"
                elif event.key == pygame.K_r:
                    if game_state == "game_over":
                        # 重置游戏
                        score = 0
                        speed = 2
                        game_time = 0
                        game_state = "playing"
                        opponent_cars.clear()
                        particles.clear()
                        spawn_timer = 0

        # 游戏进行中
        if game_state == "playing":
            # 更新游戏时间
            game_time += delta_time

            # 速度递增 - 进一步加快递增率
            speed = 8 + game_time * 1.8
            road.speed = speed

            # 生成对向车辆 - 增加更严格的间距控制
            spawn_timer += delta_time
            if spawn_timer >= spawn_interval:
                # 检查是否有足够的空间生成新车辆
                can_spawn = True
                for car in opponent_cars:
                    if car.y < 250:  # 检查更大范围
                        can_spawn = False
                        break

                if can_spawn:
                    opponent_cars.append(OpponentCar(speed, opponent_cars))
                    spawn_timer = 0
                    # 进一步缩短生成间隔
                    spawn_interval = max(0.3, 1.0 - game_time * 0.1)

            # 处理玩家输入
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]:
                player.move(-1)
            if keys[pygame.K_RIGHT]:
                player.move(1)

            # 更新道路
            road.update(delta_time)

            # 更新对向车辆
            for car in opponent_cars[:]:
                car.update(delta_time)
                if car.is_off_screen():
                    opponent_cars.remove(car)
                    score += 1  # 避开车辆得分

            # 更新粒子
            for particle in particles[:]:
                particle.update()
                if particle.is_dead():
                    particles.remove(particle)

            # 碰撞检测
            player_rect = player.get_rect()
            for car in opponent_cars:
                car_rect = car.get_rect()
                if player_rect.colliderect(car_rect):
                    # 创建碰撞粒子效果
                    for _ in range(20):
                        particles.append(Particle(
                            player.x + player.width // 2,
                            player.y + player.height // 2,
                            RED
                        ))
                    # 游戏结束
                    game_state = "game_over"
                    if score > high_score:
                        high_score = score
                        save_high_score(high_score)

            # 每秒额外得分
            score += int(delta_time)

        # 渲染
        # 填充背景
        window.fill(GRAY)

        # 绘制道路
        road.draw(window)

        # 绘制对向车辆
        for car in opponent_cars:
            car.draw(window)

        # 绘制玩家车辆
        player.draw(window)

        # 绘制粒子
        for particle in particles:
            particle.draw(window)

        # 绘制UI
        # 分数
        score_text = font_small.render(f"分数: {score}", True, WHITE)
        window.blit(score_text, (10, 10))

        # 速度
        speed_text = font_small.render(f"速度: {int(speed * 10)} KM/H", True, WHITE)
        window.blit(speed_text, (10, 40))

        # 最高分
        high_score_text = font_small.render(f"最高分: {high_score}", True, WHITE)
        window.blit(high_score_text, (10, 70))

        # 暂停画面
        if game_state == "paused":
            # 半透明覆盖
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.set_alpha(128)
            overlay.fill(BLACK)
            window.blit(overlay, (0, 0))

            # 暂停文字
            pause_text = font_large.render("暂停", True, WHITE)
            text_rect = pause_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            window.blit(pause_text, text_rect)

            # 提示文字
            hint_text = font_small.render("按 P 继续游戏", True, WHITE)
            hint_rect = hint_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 50))
            window.blit(hint_text, hint_rect)

        # 游戏结束画面
        if game_state == "game_over":
            # 半透明覆盖
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.set_alpha(128)
            overlay.fill(BLACK)
            window.blit(overlay, (0, 0))

            # 游戏结束文字
            game_over_text = font_large.render("Game Over", True, RED)
            text_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 60))
            window.blit(game_over_text, text_rect)

            # 最终分数
            final_score_text = font_medium.render(f"最终分数: {score}", True, WHITE)
            final_rect = final_score_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            window.blit(final_score_text, final_rect)

            # 最高分
            high_score_text = font_medium.render(f"最高分: {high_score}", True, WHITE)
            high_rect = high_score_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 40))
            window.blit(high_score_text, high_rect)

            # 重玩提示
            restart_text = font_small.render("按 R 重新开始游戏", True, WHITE)
            restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 80))
            window.blit(restart_text, restart_rect)

        # 更新显示
        pygame.display.flip()

    # 退出游戏
    pygame.quit()

if __name__ == "__main__":
    main()