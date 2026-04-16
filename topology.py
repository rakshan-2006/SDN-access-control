"""
Custom Mininet Topology for SDN-Based Access Control System
Author: Rakshan S - PES1UG24CS365, PES University

Topology:
    h1 (10.0.0.1) --|
    h2 (10.0.0.2) --| s1 --- Remote POX Controller
    h3 (10.0.0.3) --|
    h4 (10.0.0.4) --|

Usage:
    sudo python3 topology.py
"""

from mininet.net import Mininet
from mininet.node import RemoteController, OVSSwitch
from mininet.link import TCLink
from mininet.log import setLogLevel, info
from mininet.cli import CLI


def build_topology():
    """Build and start the network."""
    setLogLevel('info')

    net = Mininet(
        controller=RemoteController,
        switch=OVSSwitch,
        link=TCLink       # TCLink lets us set bandwidth/delay if needed
    )

    info("*** Adding Remote POX Controller\n")
    c0 = net.addController('c0', controller=RemoteController, ip='127.0.0.1', port=6633)

    info("*** Adding Switch\n")
    s1 = net.addSwitch('s1')

    info("*** Adding Hosts\n")
    h1 = net.addHost('h1', ip='10.0.0.1/24')
    h2 = net.addHost('h2', ip='10.0.0.2/24')
    h3 = net.addHost('h3', ip='10.0.0.3/24')
    h4 = net.addHost('h4', ip='10.0.0.4/24')   # Unauthorized host

    info("*** Creating Links\n")
    net.addLink(h1, s1)
    net.addLink(h2, s1)
    net.addLink(h3, s1)
    net.addLink(h4, s1)

    info("*** Starting Network\n")
    net.start()

    info("\n*** Network Topology:\n")
    info("  h1 (10.0.0.1) -- s1\n")
    info("  h2 (10.0.0.2) -- s1\n")
    info("  h3 (10.0.0.3) -- s1\n")
    info("  h4 (10.0.0.4) -- s1  [UNAUTHORIZED]\n\n")

    info("*** Access Control Policy:\n")
    info("  ALLOWED : h1 <-> h2\n")
    info("  ALLOWED : h1 <-> h3\n")
    info("  BLOCKED : h1 <-> h4 (and all other unlisted pairs)\n\n")

    info("*** Quick Test (run manually in CLI if preferred):\n")
    info("  h1 ping -c 3 h2   -> should SUCCEED\n")
    info("  h1 ping -c 3 h4   -> should FAIL\n\n")

    info("*** Dropping into Mininet CLI\n")
    CLI(net)

    info("*** Stopping Network\n")
    net.stop()


if __name__ == '__main__':
    build_topology()
