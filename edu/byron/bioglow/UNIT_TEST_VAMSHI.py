from hub import light_matrix, port
import runloop, time, motor, motor_pair, color
import Combined as RW


async def main():
    robot = RW.initializeRobot(name="Misty", mainPortLeft=port.A, mainPortRight=port.B)

    #Mission 5 (Reaching Roots)
    #Solution 1: one motion
    # await RW.moveForward(rotations=1.3,velocityPercentage=40)
    # await RW.pivotTurnRight(45)
    # await RW.moveForward(rotations=1.9,velocityPercentage=40)
    # await RW.pivotTurnLeft(45)
    # await RW.moveForward(rotations=1.4,velocityPercentage=40)
    # await RW.moveForward(rotations=0.06,velocityPercentage=40)
    # motor.run_for_degrees(port.C, 500, 1110, acceleration=10000, deceleration=10000)
    # time.sleep(3) #motor needs a bit of time to raise the attachment
    # motor.run_for_degrees(port.C, -500, 1110)

    # time.sleep(5)

    #Solution 2: hari
    
    await RW.moveForwardGyro(1.3, velocityPercentage=40)
    time.sleep(.25)
    await RW.proportionalPivotTurnRight(degreesToTurn=44, velocityPercentage=20)
    time.sleep(.25)
    await RW.moveForwardGyro(2, velocityPercentage=40) #was 2
    time.sleep(.25)
    await RW.proportionalPivotTurnLeft(degreesToTurn=43, velocityPercentage=20)
    time.sleep(.25)
    await RW.moveForwardGyro(0.4, velocityPercentage=40)
    await RW.moveStraightUntilLine(leftLightSensorPort=port.E, rightLightSensorPort=port.F, lineColor=color.BLACK, velocityPercentage=40)
    time.sleep(1)
    #await RW.moveStraightUntilLine(leftLightSensorPort=port.E, rightLightSensorPort=port.F, lineColor=color.WHITE, velocityPercentage=40)
    #time.sleep(0.25)
    await RW.moveForward(.255, velocityPercentage=40)
    await motor.run_for_degrees(port.C, 500, 1110, acceleration=10000, deceleration=10000)
    await motor.run_for_degrees(port.C, -500, 1110, acceleration=10000, deceleration=10000)
    await RW.moveBackwardGyro(0.8, velocityPercentage=40)
    #Mission 8 (Tangled)
    #await RW.moveStraightUntilLine(leftLightSensorPort=port.E, rightLightSensorPort=port.F, lineColor=color.BLACK, velocityPercentage=40)
    #time.sleep(1)
    #motor.run_for_degrees(port.C, 100, 1110)
    #await RW.moveBackward(rotations=0.3, velocityPercentage=40)
    #time.sleep(1) #motor needs a bit of time to raise the attachment
    #motor.run_for_degrees(port.C, -100, 1110)

runloop.run(main())