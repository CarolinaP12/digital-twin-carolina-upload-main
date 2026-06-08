from pybricks.hubs import PrimeHub
from pybricks.pupdevices import Motor, ColorSensor, UltrasonicSensor, ForceSensor
from pybricks.parameters import Button, Color, Direction, Port, Side, Stop
from pybricks.robotics import DriveBase
from pybricks.tools import wait, StopWatch




# Hub1 sends message on channel 1
hub = PrimeHub(broadcast_channel=1)

# Motors
arm = Motor(Port.A)        # Spinning the grabber, positive = clockwise
Grabber = Motor(Port.C)    # Grab arm, positive = open arm

# Color sensor on Port E
color_sensor = ColorSensor(Port.E)

# Timer for event log
watch = StopWatch()

# First detected item will be Case ID = 0
case_id = 0

# Colors that trigger the robot arm
TARGET_COLORS = [Color.BLUE, Color.RED, Color.YELLOW]


def color_to_text(color):
    if color == Color.BLUE:
        return "BLUE"
    elif color == Color.RED:
        return "RED"
    elif color == Color.YELLOW:
        return "YELLOW"
    else:
        return "UNKNOWN"


def log_event(case_id, event, color="-"):

    """

    Event log:

    time_ms, case_id, event, color

    """

    if color != "-":

        event = f"{event}_{color}"

    print(f"{watch.time()},{case_id},{event},{color}")


def wait_until_color_leaves():
    """
    Prevent the same brick from triggering again immediately.
    """
    while color_sensor.color() in TARGET_COLORS:
        wait(1000)


def robot_arm_program(case_id, detected_color):
    """
    moving brick to conveyer
    """
    wait(1000) #wait til brick slide down
    

    Grabber.run_until_stalled(-100, then=Stop.HOLD, duty_limit=70)
    log_event(case_id, "Arrive - End", color_to_text(detected_color))
    log_event(case_id, "Brick grabbed by first arm - Start ", color_to_text(detected_color))

    arm.run_target(100, 145, then=Stop.HOLD, wait=True)
    log_event(case_id, "Brick grabbed by first arm - End", color_to_text(detected_color))
    log_event(case_id, "Conveyer Belt - Start", color_to_text(detected_color))

    wait(500)

    Grabber.run_target(100, 10, then=Stop.HOLD, wait=True)
   

    arm.run_target(100, 0, then=Stop.HOLD, wait=True)
    # log_event(case_id, "Arm returned home", color_to_text(detected_color))

    Grabber.run_target(100, 0, then=Stop.HOLD, wait=True)
    # log_event(case_id, "Grabber reset", color_to_text(detected_color))


# Initial position
arm.reset_angle(angle=0)
Grabber.reset_angle(angle=0)

hub.light.on(Color.GREEN)

while True:

    detected = color_sensor.color()

    if detected in TARGET_COLORS:

        current_case_id = case_id

        log_event(current_case_id, "Arrive - Start", color_to_text(detected))

        # Run robot arm program first
        robot_arm_program(current_case_id, detected)

        # After the arm has returned home, send case ID to Hub2
        hub.ble.broadcast(current_case_id)
        

        # Wait until this brick leaves the sensor area
        wait_until_color_leaves()

        # Next item will get next case ID
        case_id += 1

    wait(50)

