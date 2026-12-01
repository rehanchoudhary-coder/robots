"""
Simulation Supervisor Controller for Webots 3D Simulator
--------------------------------------------------------
Used by Webots to monitor simulation state, reset poses, track ground truth
trajectory metrics, and interface with the web application bridge.
"""

import sys
import os
import json

try:
    from controller import Supervisor
    HAS_SUPERVISOR = True
except ImportError:
    HAS_SUPERVISOR = False

def run_supervisor():
    if not HAS_SUPERVISOR:
        print("[Webots Supervisor] Supervisor script ready for Webots runtime.")
        return

    supervisor = Supervisor()
    time_step = int(supervisor.getBasicTimeStep())
    robot_node = supervisor.getFromDef("SMART_ROBOT")

    if not robot_node:
        print("[Webots Supervisor] Could not find node SMART_ROBOT in world tree.")
        return

    trans_field = robot_node.getField("translation")
    rot_field = robot_node.getField("rotation")

    print("[Webots Supervisor] Monitoring active robot node...")

    while supervisor.step(time_step) != -1:
        pos = trans_field.getSFVec3f()
        rot = rot_field.getSFRotation()
        # Telemetry can be bridged to disk / socket if needed

if __name__ == "__main__":
    run_supervisor()
