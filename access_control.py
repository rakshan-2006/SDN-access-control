from pox.core import core
import pox.openflow.libopenflow_01 as of

log = core.getLogger()

allowed = [
    ("10.0.0.1", "10.0.0.2"),
    ("10.0.0.2", "10.0.0.1"),
    ("10.0.0.1", "10.0.0.3"),
    ("10.0.0.3", "10.0.0.1") 
]

def _handle_PacketIn(event):
    packet = event.parsed
    ip = packet.find('ipv4')

    if not packet.parsed:
        return

    # Allow ARP (important)
    if ip is None:
        msg = of.ofp_packet_out()
        msg.data = event.ofp
        msg.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
        event.connection.send(msg)
        return

    src = str(ip.srcip)
    dst = str(ip.dstip)

    if (src, dst) in allowed:
        log.info(f"Allowed: {src} -> {dst}")

        # INSTALL FLOW RULE
        msg = of.ofp_flow_mod()
        msg.match.dl_type = 0x800   # IPv4
        msg.match.nw_src = src
        msg.match.nw_dst = dst
        msg.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
        event.connection.send(msg)

    else:
        log.info(f"Blocked: {src} -> {dst}")

        # DROP RULE (no actions)
        msg = of.ofp_flow_mod()
        msg.match.dl_type = 0x800
        msg.match.nw_src = src
        msg.match.nw_dst = dst
        event.connection.send(msg)

def launch():
    core.openflow.addListenerByName("PacketIn", _handle_PacketIn)
