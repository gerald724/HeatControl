import math

#

colorHighlight = '#1FAAFF'

def __hexString(n):
    ret = hex(n)[2:]
    if len(ret) < 2:
        ret = '0' + ret
    return ret

def __sin(angle):
    if angle > 360:
        angle -= 360
    if angle < 0:
        angle += 360
    return math.sin(math.radians(angle))

def __cos(angle):
    if angle > 360:
        angle -= 360
    if angle < 0:
        angle += 360
    return math.cos(math.radians(angle))


def angleColor(angle, intensity):
    r = int((__sin(angle) + 1) / 2 * 255 * intensity)
    g = int((__sin(angle+120) + 1) / 2 * 255 * intensity)
    b = int((__sin(angle+240) + 1) / 2 * 255 * intensity)
    return f'#{__hexString(r)}{__hexString(g)}{__hexString(b)}'


def colorCircle(canv, x, y, radius, intensity):
    size = int(radius / 15)
    for i in range(0, 36):
        angle = i * 10
        pos_x = x + __sin(angle) * radius
        pos_y = y + __cos(angle) * radius
        color = angleColor(angle, intensity)
        canv.create_oval(pos_x - size, pos_y - size, pos_x + size, pos_y + size, fill=color, tags='test')
        canv.create_text(pos_x, pos_y, fill='black', text=f'{angle}', font=('Arial', round(size)),
                         anchor='c', tags='test')


class ColorScale:
    def __init__(self, minAngle, maxAngle, minValue, maxValue):
        self.__minAngle = minAngle
        self.__maxAngle = maxAngle
        self.__angleRange = maxAngle - minAngle
        self.__minValue = minValue
        self.__maxValue = maxValue
        self.__valueRange = maxValue - minValue
        
    def valueToColor(self, value, intensity=1.0):
        value = max(value, self.__minValue)       # values beyond min/max get pulled to min/max
        value = min(value, self.__maxValue)
        angle = self.__minAngle + (value - self.__minValue) / self.__valueRange * self.__angleRange
        return angleColor(angle, intensity)

    

