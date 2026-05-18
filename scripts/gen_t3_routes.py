"""Generate route files for all T-intersection cases."""
import os

DEMANDS = {
    0:    (0,    0),
    300:  (300,  200),
    600:  (600,  400),
    900:  (900,  600),
    1200: (1200, 800),
}

EV_VTYPE = """\
    <vType id="evType"
           vClass="emergency" guiShape="emergency"
           accel="3.0" decel="6.0" sigma="0.1"
           length="5.0" maxSpeed="29.0" speedFactor="1.8"
           color="1,0,0"
           lcStrategic="1.0" lcCooperative="1.0"
           lcSpeedGain="2.0" lcKeepRight="0.0">
        <param key="has.bluelight.device" value="true"/>
    </vType>"""

CAR_VTYPE = """\
    <vType id="carType"
           vClass="passenger"
           accel="2.6" decel="4.5" sigma="0.5"
           length="5.0" maxSpeed="16.67" color="0.6,0.6,0.6"/>"""

ROOT = os.path.join(os.path.dirname(__file__), "..", "cases")

for lane in [1, 2]:
    dept = "best" if lane == 2 else "0"
    for d, (bg, cross) in DEMANDS.items():
        folder = os.path.join(ROOT, f"t3_lane_{lane}_demand_{d}")
        lines = ['<?xml version="1.0" encoding="UTF-8"?>', "<routes>"]

        lines.append(EV_VTYPE)
        if bg > 0:
            lines.append(CAR_VTYPE)

        lines.append('    <route id="mainRoute"       edges="A0C0 C0B0"/>')
        # cross traffic: from D0, half turns right (→B0), half turns left (→A0)
        lines.append('    <route id="crossRoute_east" edges="D0C0 C0B0"/>')
        lines.append('    <route id="crossRoute_west" edges="D0C0 C0A0"/>')

        if bg > 0:
            lines.append(f"""\
    <flow id="bgFlow" type="carType" route="mainRoute"
          begin="0" end="300" vehsPerHour="{bg}"
          departLane="{dept}" departSpeed="max"/>""")
            half = cross // 2
            lines.append(f"""\
    <flow id="crossFlow_east" type="carType" route="crossRoute_east"
          begin="0" end="300" vehsPerHour="{half}"
          departLane="{dept}" departSpeed="max"/>
    <flow id="crossFlow_west" type="carType" route="crossRoute_west"
          begin="0" end="300" vehsPerHour="{half}"
          departLane="{dept}" departSpeed="max"/>""")

        lines.append(f"""\
    <vehicle id="EV_0" type="evType" route="mainRoute"
             depart="100" departLane="{dept}" departSpeed="max"/>""")
        lines.append("</routes>")

        with open(os.path.join(folder, "route.rou.xml"), "w") as f:
            f.write("\n".join(lines) + "\n")
        print(f"Written: t3_lane_{lane}_demand_{d}/route.rou.xml")
