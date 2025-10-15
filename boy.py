from pico2d import load_image, get_time
from sdl2 import SDL_KEYDOWN, SDLK_SPACE, SDLK_RIGHT, SDL_KEYUP, SDLK_LEFT

from state_machine import StateMachine
#이벤트를 체크하는 함수들을 구현
def space_down(e):
    return e[0] =='INPUT' and e[1].type == SDL_KEYDOWN and e[1].key == SDLK_SPACE

def time_out(e):
    return e[0] == 'TIME_OUT'

def right_down(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYDOWN and e[1].key == SDLK_RIGHT

def right_up(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYUP and e[1].key == SDLK_RIGHT

def left_down(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYDOWN and e[1].key == SDLK_LEFT

def left_up(e):
    return e[0] == 'INPUT' and e[1].type == SDL_KEYUP and e[1].key == SDLK_LEFT

def a_down(e):
    from sdl2 import SDLK_a
    return e[0] == 'INPUT' and e[1].type == SDL_KEYDOWN and e[1].key == SDLK_a




class AutoRun:

    def __init__(self, boy):
        self.boy = boy
        self.y = boy.y


    def enter(self,e):
        self.boy.scale = 250 #크기
        self.boy.speed = 20 #속도

        self.boy.dir = self.boy.face_dir
        if self.boy.dir == 0: self.boy.dir = 1

        self.boy.y = 130 #위치


        self.boy.wait_start_time = get_time()


    def exit(self,e):
        self.boy.scale = 100
        self.boy.speed = 5
        self.boy.dir = 0
        self.boy.y=90

        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8
        self.boy.x += self.boy.dir * self.boy.speed
        #화면 밖 안나가게 하기
        if self.boy.x <25 or self.boy.x >775:
            self.boy.dir *= -1 #방향 전환
            self.boy.face_dir= self.boy.dir #바라보는 방향도 전환
        #자동 달리기 5초 후 멈추기
        if get_time() - self.boy.wait_start_time > 5.0:
            self.boy.state_machine.handle_state_event(('TIME_OUT',None))



    def draw(self):
        if self.boy.face_dir == 1: # right
            self.boy.image.clip_draw(self.boy.frame * 100, 100, 100, 100, self.boy.x , self.boy.y ,self.boy.scale,self.boy.scale)
        else: # face_dir == -1: # left
            self.boy.image.clip_draw(self.boy.frame * 100, 0, 100, 100, self.boy.x, self.boy.y,self.boy.scale,self.boy.scale)



class Run:

    def __init__(self, boy):
        self.boy = boy

    def enter(self,e):
        if right_down(e) or left_up(e):
            self.boy.dir = self.boy.face_dir=1
        elif left_down(e) or right_up(e):
            self.boy.dir =self.boy.face_dir= -1

    def exit(self,e):
        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8
        self.boy.x += self.boy.dir * 5

    def draw(self):
        if self.boy.face_dir == 1: # right
            self.boy.image.clip_draw(self.boy.frame * 100, 100, 100, 100, self.boy.x , self.boy.y ,100,100)
        else: # face_dir == -1: # left
            self.boy.image.clip_draw(self.boy.frame * 100, 0, 100, 100, self.boy.x, self.boy.y,100,100)



class Sleep:

    def __init__(self, boy):
        self.boy = boy

    def enter(self,e):
        self.boy.dir = 0

    def exit(self,e):
        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8

    def draw(self):
        if self.boy.face_dir == 1: # right
            self.boy.image.clip_composite_draw(self.boy.frame * 100, 300, 100, 100, 3.141592/2, '', self.boy.x -25, self.boy.y -25,100,100)
        else: # face_dir == -1: # left
            self.boy.image.clip_composite_draw(self.boy.frame * 100, 200, 100, 100, -3.141592/2, '', self.boy.x+25, self.boy.y-25,100,100)


class Idle:

    def __init__(self, boy):
        self.boy = boy

    def enter(self,e):
        self.boy.dir = 0
        self.boy.wait_start_time = get_time()
        self.boy.y = 90

    def exit(self,e):
        pass

    def do(self):
        self.boy.frame = (self.boy.frame + 1) % 8
        if get_time() - self.boy.wait_start_time > 5.0:
            self.boy.state_machine.handle_state_event(('TIME_OUT',None))

    def draw(self):
        if self.boy.face_dir == 1: # right
            self.boy.image.clip_draw(self.boy.frame * 100, 300, 100, 100, self.boy.x, self.boy.y)
        else: # face_dir == -1: # left
            self.boy.image.clip_draw(self.boy.frame * 100, 200, 100, 100, self.boy.x, self.boy.y)


class Boy:
    def __init__(self):
        self.x, self.y = 400, 90
        self.frame = 0
        self.face_dir = 1
        self.dir = 0
        self.image = load_image('animation_sheet.png')

        self.IDLE = Idle(self)
        self.SLEEP = Sleep(self) #새로운 슬립 상태 생성
        self.RUN = Run(self)
        self.AUTORUN = AutoRun(self) #자동 달리기 상태

        self.state_machine = StateMachine(
            self.IDLE,
            {
                self.SLEEP : {space_down : self.IDLE},
                self.IDLE : {time_out: self.SLEEP, right_up: self.RUN, right_down : self.RUN, left_up: self.RUN, left_down : self.RUN, a_down: self.AUTORUN },
                self.RUN : {right_down: self.IDLE, right_up: self.IDLE, left_down: self.IDLE,left_up:self.IDLE},
                self.AUTORUN: {time_out: self.IDLE, right_down: self.RUN, left_down:self.RUN }
            })


    def update(self):
        self.state_machine.update()

    def handle_event(self, event):
        #들어온 외부 키 입력 등을 상태 머신에 전달하기 위해서
        #튜플화 시킨 후, 전달
        self.state_machine.handle_state_event(('INPUT', event))

    def draw(self):
        self.state_machine.draw()
