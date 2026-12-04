#!/usr/bin/env python3
import math
import sys

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *

N = 40
vertices = []
normals = []

viewer = [0.0, 0.0, 12.0]

theta0 = 0.0
phi0 = 0.0
theta1 = 180.0
phi1 = 20.0
radius = 6.5
pix2angle = 1.0

left_mouse_button_pressed = 0
right_mouse_button_pressed = 0
mouse_x_pos_old = 0
mouse_y_pos_old = 0
delta_x = 0
delta_y = 0

mat_ambient = [1.0, 1.0, 1.0, 1.0]
mat_diffuse = [1.0, 1.0, 1.0, 1.0]
mat_specular = [1.0, 1.0, 1.0, 1.0]
mat_shininess = 20.0

light_ambient = [0.1, 0.1, 0.0, 1.0]
light_diffuse = [0.8, 0.8, 0.0, 1.0]
light_specular = [1.0, 1.0, 1.0, 1.0]
light_position = [0.0, 0.0, 6.5, 1.0]

light1_ambient = [0.1, 0.0, 0.0, 1.0]
light1_diffuse = [1.0, 0.0, 0.0, 1.0]
light1_specular = [1.0, 0.3, 0.3, 1.0]
light1_position = [-6.5, 0.0, 0.0, 1.0]

att_constant = 1.0
att_linear = 0.05
att_quadratic = 0.001

light_components = [light_ambient, light_diffuse, light_specular]
component_names = ["ambient", "diffuse", "specular"]
channel_names = ["R", "G", "B"]
selected_index = 0

show_normals = True


def egg(u, v):
    r = -90 * u**5 + 225 * u**4 - 270 * u**3 + 180 * u**2 - 45 * u
    x = r * math.cos(math.pi * v)
    y = 160 * u**4 - 320 * u**3 + 160 * u**2 - 5
    z = r * math.sin(math.pi * v)
    return (x, y, z)


def egg_normal(u, v):
    if u == 0.0 or u == 1.0:
        return (0.0, -1.0, 0.0)
    if abs(u - 0.5) < 1e-6:
        return (0.0, 1.0, 0.0)

    r = -90 * u**5 + 225 * u**4 - 270 * u**3 + 180 * u**2 - 45 * u
    ru = -450 * u**4 + 900 * u**3 - 810 * u**2 + 360 * u - 45

    xu = ru * math.cos(math.pi * v)
    xv = -math.pi * r * math.sin(math.pi * v)
    yu = 640 * u**3 - 960 * u**2 + 320 * u
    yv = 0.0
    zu = ru * math.sin(math.pi * v)
    zv = math.pi * r * math.cos(math.pi * v)

    nx = yu * zv - zu * yv
    ny = zu * xv - xu * zv
    nz = xu * yv - yu * xv

    length = math.sqrt(nx**2 + ny**2 + nz**2)
    if length > 0:
        nx /= length
        ny /= length
        nz /= length

    if u > 0.5:
        nx = -nx
        ny = -ny
        nz = -nz

    return (nx, ny, nz)


def build():
    for i in range(N):
        u = i / (N - 1)
        row_v = []
        row_n = []
        for j in range(N):
            v = j / (N - 1)
            row_v.append(egg(u, v))
            row_n.append(egg_normal(u, v))
        vertices.append(row_v)
        normals.append(row_n)


def vertex(p, n):
    glNormal3f(*n)
    glVertex3f(*p)


def egg_triangles():
    glBegin(GL_TRIANGLES)
    for i in range(N - 1):
        for j in range(N - 1):
            vertex(vertices[i][j], normals[i][j])
            vertex(vertices[i + 1][j], normals[i + 1][j])
            vertex(vertices[i + 1][j + 1], normals[i + 1][j + 1])
            vertex(vertices[i][j], normals[i][j])
            vertex(vertices[i + 1][j + 1], normals[i + 1][j + 1])
            vertex(vertices[i][j + 1], normals[i][j + 1])
    glEnd()


def egg_normals():
    glDisable(GL_LIGHTING)
    glColor3f(0.0, 1.0, 0.0)
    glBegin(GL_LINES)
    for i in range(N):
        for j in range(N):
            vx, vy, vz = vertices[i][j]
            nx, ny, nz = normals[i][j]
            glVertex3f(vx, vy, vz)
            glVertex3f(vx + nx, vy + ny, vz + nz)
    glEnd()
    glEnable(GL_LIGHTING)


def update_light0():
    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular)

def update_light1():
    glLightfv(GL_LIGHT1, GL_AMBIENT, light1_ambient)
    glLightfv(GL_LIGHT1, GL_DIFFUSE, light1_diffuse)
    glLightfv(GL_LIGHT1, GL_SPECULAR, light1_specular)

def light_sphere(xs, ys, zs):
    glPushMatrix()
    glTranslatef(xs, ys, zs)
    quadric = gluNewQuadric()
    gluQuadricDrawStyle(quadric, GLU_LINE)
    gluSphere(quadric, 0.5, 6, 5)
    gluDeleteQuadric(quadric)
    glPopMatrix()


def startup():
    build()
    update_viewport(None, 400, 400)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)

    glMaterialfv(GL_FRONT, GL_AMBIENT, mat_ambient)
    glMaterialfv(GL_FRONT, GL_DIFFUSE, mat_diffuse)
    glMaterialfv(GL_FRONT, GL_SPECULAR, mat_specular)
    glMaterialf(GL_FRONT, GL_SHININESS, mat_shininess)

    update_light0()
    glLightfv(GL_LIGHT0, GL_POSITION, light_position)

    glLightf(GL_LIGHT0, GL_CONSTANT_ATTENUATION, att_constant)
    glLightf(GL_LIGHT0, GL_LINEAR_ATTENUATION, att_linear)
    glLightf(GL_LIGHT0, GL_QUADRATIC_ATTENUATION, att_quadratic)

    update_light1()
    glLightfv(GL_LIGHT1, GL_POSITION, light1_position)

    glLightf(GL_LIGHT1, GL_CONSTANT_ATTENUATION, att_constant)
    glLightf(GL_LIGHT1, GL_LINEAR_ATTENUATION, att_linear)
    glLightf(GL_LIGHT1, GL_QUADRATIC_ATTENUATION, att_quadratic)

    glShadeModel(GL_SMOOTH)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_LIGHT1)


def shutdown():
    pass


def render(time):
    global theta0, phi0, theta1, phi1, delta_x, delta_y

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

    if left_mouse_button_pressed:
        theta0 -= delta_x * pix2angle
        phi0 -= delta_y * pix2angle

    if right_mouse_button_pressed:
        theta1 -= delta_x * pix2angle
        phi1 -= delta_y * pix2angle

    delta_x = 0
    delta_y = 0

    theta0 %= 360.0
    phi0 %= 360.0
    theta1 %= 360.0
    phi1 %= 360.0

    t0 = math.radians(theta0)
    p0 = math.radians(phi0)
    xs0 = radius * math.cos(t0) * math.cos(p0)
    ys0 = radius * math.sin(p0)
    zs0 = radius * math.sin(t0) * math.cos(p0)
    light_position[0] = xs0
    light_position[1] = ys0
    light_position[2] = zs0
    glLightfv(GL_LIGHT0, GL_POSITION, light_position)

    t1 = math.radians(theta1)
    p1 = math.radians(phi1)
    xs1 = radius * math.cos(t1) * math.cos(p1)
    ys1 = radius * math.sin(p1)
    zs1 = radius * math.sin(t1) * math.cos(p1)
    light1_position[0] = xs1
    light1_position[1] = ys1
    light1_position[2] = zs1
    glLightfv(GL_LIGHT1, GL_POSITION, light1_position)

    light_sphere(xs0, ys0, zs0)
    light_sphere(xs1, ys1, zs1)

    egg_triangles()
    if show_normals:
        egg_normals()

    glFlush()


def update_viewport(window, width, height):
    global pix2angle
    pix2angle = 360.0 / width

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    gluPerspective(70, 1.0, 0.1, 300.0)

    if width <= height:
        glViewport(0, int((height - width) / 2), width, width)
    else:
        glViewport(int((width - height) / 2), 0, height, height)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def keyboard_key_callback(window, key, scancode, action, mods):
    global selected_index, show_normals

    if action == GLFW_RELEASE:
        return

    if key == GLFW_KEY_ESCAPE:
        glfwSetWindowShouldClose(window, GLFW_TRUE)
    elif key == GLFW_KEY_LEFT:
        selected_index = (selected_index - 1) % 9
        comp = selected_index // 3
        chan = selected_index % 3
        print(f"Wybrano: {component_names[comp]}[{channel_names[chan]}] = {light_components[comp][chan]:.1f}")
    elif key == GLFW_KEY_RIGHT:
        selected_index = (selected_index + 1) % 9
        comp = selected_index // 3
        chan = selected_index % 3
        print(f"Wybrano: {component_names[comp]}[{channel_names[chan]}] = {light_components[comp][chan]:.1f}")
    elif key == GLFW_KEY_UP:
        comp = selected_index // 3
        chan = selected_index % 3
        light_components[comp][chan] = min(1.0, round(light_components[comp][chan] + 0.1, 1))
        update_light0()
        print(f"{component_names[comp]}: {light_components[comp][:3]}")
    elif key == GLFW_KEY_DOWN:
        comp = selected_index // 3
        chan = selected_index % 3
        light_components[comp][chan] = max(0.0, round(light_components[comp][chan] - 0.1, 1))
        update_light0()
        print(f"{component_names[comp]}: {light_components[comp][:3]}")
    elif key == GLFW_KEY_SPACE:
        show_normals = not show_normals


def mouse_motion_callback(window, x_pos, y_pos):
    global delta_x, delta_y
    global mouse_x_pos_old, mouse_y_pos_old

    delta_x += x_pos - mouse_x_pos_old
    delta_y += y_pos - mouse_y_pos_old
    mouse_x_pos_old = x_pos
    mouse_y_pos_old = y_pos


def mouse_button_callback(window, button, action, mods):
    global left_mouse_button_pressed, right_mouse_button_pressed

    pressed = 1 if action == GLFW_PRESS else 0

    if button == GLFW_MOUSE_BUTTON_LEFT:
        left_mouse_button_pressed = pressed
    elif button == GLFW_MOUSE_BUTTON_RIGHT:
        right_mouse_button_pressed = pressed


def main():
    if not glfwInit():
        sys.exit(-1)

    window = glfwCreateWindow(400, 400, __file__, None, None)
    if not window:
        glfwTerminate()
        sys.exit(-1)

    glfwMakeContextCurrent(window)
    glfwSetFramebufferSizeCallback(window, update_viewport)
    glfwSetKeyCallback(window, keyboard_key_callback)
    glfwSetCursorPosCallback(window, mouse_motion_callback)
    glfwSetMouseButtonCallback(window, mouse_button_callback)
    glfwSwapInterval(1)

    startup()
    while not glfwWindowShouldClose(window):
        render(glfwGetTime())
        glfwSwapBuffers(window)
        glfwPollEvents()
    shutdown()

    glfwTerminate()


if __name__ == '__main__':
    main()