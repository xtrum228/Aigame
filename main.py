# main.py
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle, Line, Ellipse
from kivy.clock import Clock
import random

class GameCanvas(Widget):
    def __init__(self, **kwargs):
        super(GameCanvas, self).__init__(**kwargs)
        self.car_x = 0
        self.car_y = 100
        self.car_width = 60
        self.car_height = 110
        
        self.road_x = 100
        self.road_width = 300
        
        self.obstacles = []
        self.score = 0
        self.game_over = False
        
        # Привязка управления тачпадом / мышью
        self.touch_x = None
        
        # Запуск игрового цикла (60 FPS)
        Clock.schedule_interval(self.update, 1.0 / 60.0)

    def on_size(self, *args):
        # Центрируем дорогу при изменении размера экрана
        self.road_x = (self.width - self.road_width) / 2
        self.car_x = self.road_x + (self.road_width - self.car_width) / 2

    def on_touch_down(self, touch):
        self.touch_x = touch.x
        if self.game_over:
            self.restart_game()

    def on_touch_move(self, touch):
        self.touch_x = touch.x

    def on_touch_up(self, touch):
        self.touch_x = None

    def restart_game(self):
        self.obstacles.clear()
        self.score = 0
        self.game_over = False
        self.car_x = self.road_x + (self.road_width - self.car_width) / 2

    def update(self, dt):
        if self.game_over:
            return

        # Плавное движение машины за пальцем
        if self.touch_x is not None:
            target_x = self.touch_x - self.car_width / 2
            # Ограничиваем движение в пределах дороги
            min_x = self.road_x + 10
            max_x = self.road_x + self.road_width - self.car_width - 10
            self.car_x += (target_x - self.car_x) * 0.2
            self.car_x = max(min_x, min(self.car_x, max_x))

        # Спавн препятствий (других машин)
        if random.random() < 0.02:
            obs_w = 60
            obs_h = 110
            obs_x = random.uniform(self.road_x + 10, self.road_x + self.road_width - obs_w - 10)
            obs_y = self.height + 150
            self.obstacles.append({'x': obs_x, 'y': obs_y, 'w': obs_w, 'h': obs_h})

        # Движение препятствий вниз (имитация скорости)
        speed = 7 + (self.score * 0.05)
        for obs in self.obstacles:
            obs['y'] -= speed

        # Удаление уехавших препятствий и начисление очков
        self.obstacles = [obs for obs in self.obstacles if obs['y'] > -150]
        self.score += 1

        # Проверка столкновений
        car_rect = (self.car_x, self.car_y, self.car_width, self.car_height)
        for obs in self.obstacles:
            obs_rect = (obs['x'], obs['y'], obs['w'], obs['h'])
            if self.check_collision(car_rect, obs_rect):
                self.game_over = True

        self.render_graphics()

    def check_collision(self, rect1, rect2):
        x1, y1, w1, h1 = rect1
        x2, y2, w2, h2 = rect2
        return (x1 < x2 + w2 and x1 + w1 > x2 and y1 < y2 + h2 and y1 + h1 > y2)

    def render_graphics(self):
        self.canvas.clear()
        with self.canvas:
            # Неоновый ночной фон (темно-синий градиент/заливка)
            Color(0.05, 0.02, 0.1, 1)
            Rectangle(pos=(0, 0), size=(self.width, self.height))

            # Дорога (асфальт)
            Color(0.15, 0.15, 0.18, 1)
            Rectangle(pos=(self.road_x, 0), size=(self.road_width, self.height))

            # Неоновые светящиеся обочины дороги
            Color(0, 0.9, 1, 0.8) # Голубое свечение
            Line(points=[self.road_x, 0, self.road_x, self.height], width=3)
            Line(points=[self.road_x + self.road_width, 0, self.road_x + self.road_width, self.height], width=3)

            # Препятствия (встречные авто)
            for obs in self.obstacles:
                Color(0.9, 0.1, 0.2, 1) # Красный корпус
                Rectangle(pos=(obs['x'], obs['y']), size=(obs['w'], obs['h']))
                # Фары встречки
                Color(1, 1, 0, 1)
                Rectangle(pos=(obs['x'] + 5, obs['y'] + obs['h'] - 5), size=(10, 5))
                Rectangle(pos=(obs['x'] + obs['w'] - 15, obs['y'] + obs['h'] - 5), size=(10, 5))

            # Машина игрока (неоновый киберпанк-стиль)
            Color(0.1, 1, 0.5, 1)
            Rectangle(pos=(self.car_x, self.car_y), size=(self.car_width, self.car_height))
            
            # Задние фонари игрока (красное свечение)
            Color(1, 0, 0.3, 1)
            Rectangle(pos=(self.car_x + 5, self.car_y), size=(10, 5))
            Rectangle(pos=(self.car_x + self.car_width - 15, self.car_y), size=(10, 5))

            # Если Game Over, выводим инфо (текст рендерится через Kivy Label, здесь упрощенно визуалом)
            if self.game_over:
                Color(0, 0, 0, 0.7)
                Rectangle(pos=(0, 0), size=(self.width, self.height))


class NeonRacerApp(App):
    def build(self):
        return GameCanvas()

if __name__ == '__main__':
    NeonRacerApp().run()
