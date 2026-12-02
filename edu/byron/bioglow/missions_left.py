from hub import port, motion_sensor
import runloop, time, motor, motor_pair, color, hub, color_sensor
import Combined as RW


# works 11/4/26
async def carTurn(degreesToTurn, velocity=554) -> None:
    '''Completes a fixed radius arc turn up to 179 degrees. \n
            Input parameters:
                degreesToTurn: positive value if turning to right and negative if turning to left
                velocity: (deg/sec) Medium motor range = -1110 to 1110
    '''

    print("In pivotTurn, degreesToTurn = " + str(degreesToTurn) + ", velocity = " + str(velocity) + ".")

    motion_sensor.reset_yaw(0)
    time.sleep(0.1) #reset yaw can take a bit of time to complete
    #await runloop.until(motion_sensor.stable) #commented out because this check was taking too long each call for little gain

    if(degreesToTurn > 0):
        motor_pair.move_tank(motor_pair.PAIR_1, int(velocity*0.75), int(velocity*0.25)) #right turn
        #motor_pair.move(motor_pair.PAIR_1, 50, velocity=velocity) #alternative way to pivot turn right
    else:
        motor_pair.move_tank(motor_pair.PAIR_1, int(velocity*0.25), int(velocity*0.75)) #left turn
        #motor_pair.move(motor_pair.PAIR_1, -50, velocity=velocity) #alternative way to pivot turn left

    #lambda makes function with parameters callable since runloop.until() expects a function with no parameters
    await runloop.until(lambda: __turnCompleted(degreesToTurn))
    motor_pair.stop(motor_pair.PAIR_1)

    #multiplying by -0.1 makes yaw angle match values in hub
    print("Degrees turned: ", motion_sensor.tilt_angles()[0] * -0.1)

    return


#Returns true if the gyro yaw angle has reached the degreesToTurn value indicating that a turn has been completed.
def __turnCompleted(degreesToTurn) -> bool:
    #multiplying by -0.1 makes yaw angle match values in hub
    return abs(motion_sensor.tilt_angles()[0] * -0.1) >= abs(degreesToTurn)


async def _runMission1() -> None:
    #Mission 1 (Drone Survey)
    await RW.moveForward(rotations=4.76, velocityPercentage=100)
    await RW.moveBackward(rotations=2.2, velocityPercentage=100)
    await RW.pivotTurnLeft(23.56)
    await RW.moveForward(rotations=2.95, velocityPercentage=100)
    await carTurn(degreesToTurn=45)
    await RW.moveForward(rotations=3, velocityPercentage=100, acceleration=10000, deceleration=4000)
    return


async def _runMission2():
    ##Mission 2 (Exploding Seeds)
    await RW.proportionalPivotTurnRight(degreesToTurn=40, velocityPercentage=25)
    await RW.moveForwardGyro(1.8, 100)
    await motor.run_for_degrees(port.C, 980, 1000) #1110 is 100% velocity on a medium motor
    await RW.moveBackward(rotations=2, velocityPercentage=100, acceleration=10000, deceleration=4000) #acceleration/deceleration of 10,000 is max

    motor.run_for_degrees(port.C, -980, 1110)
    await RW.moveBackward(1, velocityPercentage=100) #squares up against wall

    return


async def _runMission3() -> None:
    #Mission 3 (Flip the Rock)
    #19.6035381584 WHEEL CIRCUMFERENCE
    motor.run_for_degrees(port.C, 2000, 1110)
    time.sleep(0.5) #motor needs a bit of time to raise the attachment

    #don't need gyro correction because masher aligns
    await RW.moveForward(rotations=2.38, velocityPercentage=100, acceleration=5000, deceleration=1000)
    motor.run_for_degrees(port.C, -1800, 1110)

    #this works if running alone
    await RW.moveBackward(rotations=2.41, velocityPercentage=100, acceleration=10000, deceleration=4000) #acceleration/deceleration of 10,000 is max
    #await RW.moveBackwardGyro(2.41, 30) #this is best if combining with another mission

    return


async def runMission2and3and1() -> None:
    await _runMission2()
    time.sleep(2)
    await _runMission3()
    time.sleep(10)
    await _runMission1()
    return


async def main():
    robot = RW.initializeRobot(name="Misty", mainPortLeft=port.A, mainPortRight=port.B)

    #mission selector
    waitingForSelection = True
    missionSelected = 0

    colors = [color.GREEN, color.AZURE, color.ORANGE, color.MAGENTA, color.YELLOW, color.PURPLE]
    alphabet = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N']
    hub.light.color(0, colors[missionSelected]) #set center button start color
    hub.light.color(1, colors[missionSelected]) #set bluetooth button start color
    hub.light_matrix.write(str(alphabet[missionSelected]))

    while(waitingForSelection):
        if(hub.button.pressed(hub.button.RIGHT)): #right arrow (2) increases the mission number
            time.sleep(0.25) #prevent accidental doubleclicks
            missionSelected = missionSelected + 1
            hub.light_matrix.write(str(alphabet[missionSelected % 14])) #show letters for each mission so it is different than program number
            hub.light.color(0, colors[missionSelected % 6]) #set center button color from color array
            hub.light.color(1, colors[missionSelected % 6]) #set bluetooth button color from color array
            hub.sound.beep(freq=85, volume=100, duration=250)
        elif(hub.button.pressed(hub.button.LEFT)): #left arrow (0) decreases the mission number
            time.sleep(0.25) #prevent accidental doubleclicks
            missionSelected = missionSelected - 1
            hub.light_matrix.write(str(alphabet[missionSelected % 14])) #show letters for each mission so it is different than program number
            hub.light.color(0, colors[missionSelected % 6]) #set center button color from color array
            hub.light.color(1, colors[missionSelected % 6]) #set bluetooth button color from color array
            hub.sound.beep(freq=300, volume=100, duration=250)
        elif(hub.button.pressed(3)): #bluetooth button is used to run each mission
            if missionSelected == 0:
                print("Running mission 0.")
                await runMission2and3and1()
            elif missionSelected == 1:
                print("Running mission 1.")
                await _runMission3()
            elif missionSelected == 2:
                print("Running mission 2.")
                await _runMission1()
            elif missionSelected == 3:
                print("Running mission 3.")
                #call mission 3
            elif missionSelected == -1:
                print("Checking right light sensor reflection.")
                hub.light_matrix.write(str(color_sensor.reflection(port.F)), 100, 700)
                print("Black light reflection is: ", RW.BLACK_LINE_LIGHT_REFLECTION)
            
runloop.run(main())