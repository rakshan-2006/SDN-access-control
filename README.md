# SDN-Based Access Control System using POX

## 📌 Problem Statement
Implement an SDN-based access control system using a POX controller and Mininet. The controller enforces communication policies by allowing or blocking traffic between hosts based on predefined whitelist rules. Unauthorized hosts are blocked at the flow level using OpenFlow.

---

## 🛠️ Tools Used
- Mininet (Network Emulator)
- POX Controller (SDN Controller)
- Open vSwitch
- Linux (Ubuntu Virtual Machine)

---

## 🌐 Network Topology

```
  h1 (10.0.0.1) --|
  h2 (10.0.0.2) --| s1 ---- POX Controller (127.0.0.1:6633)
  h3 (10.0.0.3) --|
  h4 (10.0.0.4) --|  <-- UNAUTHORIZED HOST
```

- Single switch topology (s1)
- 4 hosts: h1, h2, h3, h4
- All hosts connected to switch s1
- Controller runs remotely on localhost port 6633

### topology.py
A custom topology file (`topology.py`) is used instead of the default Mininet CLI command. It explicitly defines each host with a fixed IP address, connects them to switch s1, and points to the remote POX controller at `127.0.0.1:6633`. Using a custom topology file ensures IP assignments are consistent with the access control policy and makes the setup reproducible. It also prints the active policy and test hints when the network starts.

---

## 🔐 Access Control Policy

| Pair       | Policy  |
|------------|---------|
| h1 ↔ h2    | ALLOWED |
| h1 ↔ h3    | ALLOWED |
| h1 ↔ h4    | BLOCKED |
| All others | BLOCKED |

---

## ⚙️ Execution Steps

### Prerequisites
```bash
sudo apt-get install mininet
git clone https://github.com/noxrepo/pox ~/pox
```

### Step 1: Copy controller into POX
```bash
cp ~/Downloads/sdn-access/access_control.py ~/pox/misc/access_control.py
```

### Step 2: Start POX Controller — Terminal 1
```bash
cd ~/pox
./pox.py misc.access_control
```
You should see: `Access Control controller started.`  
Leave this terminal running.

### Step 3: Start Mininet — Terminal 2
```bash
sudo mn -c
sudo python3 ~/Downloads/sdn-access/topology.py
```
This drops you into the Mininet CLI (`mininet>`).

### Step 4: Verify Topology (inside Mininet CLI)
```
mininet> nodes
mininet> net
```

---

## 🧪 Test Cases

Run these inside the Mininet CLI:

| Test Case | Command | Expected Result |
|-----------|---------|----------------|
| Allowed Communication | `h1 ping -c 3 h2` | Success |
| Allowed Communication | `h1 ping -c 3 h3` | Success |
| Blocked Communication | `h1 ping -c 3 h4` | 100% packet loss |
| Regression Test | Add h1↔h3 to whitelist, rerun | h1 ping h3 succeeds |

---

## 📊 Flow Rule Implementation

- Controller listens to `PacketIn` events
- ARP packets are always flooded (needed for IP resolution)
- IPv4 packets are checked against the whitelist
- Allowed pairs → `ofp_flow_mod` with `OFPP_FLOOD` action
- Blocked pairs → `ofp_flow_mod` with no action (DROP)

### Match Fields:
- `dl_type = 0x0800` (IPv4)
- Source IP (`nw_src`)
- Destination IP (`nw_dst`)

### Actions:
- Forward → Allowed traffic
- Drop (no action) → Blocked traffic

### Verify flow table (Terminal 3, while Mininet is running):
```bash
sudo ovs-ofctl dump-flows s1
```

---

## 📈 Performance Testing

### Latency Test (inside Mininet CLI):
```
mininet> h1 ping -c 5 h2
```
Observe RTT (Round Trip Time) in ms.

### Throughput Test (inside Mininet CLI):
```
mininet> h1 iperf -s &
mininet> h2 iperf -c h1
```
Observe bandwidth in Mbps.

---

## 🔁 Validation / Regression Testing

Initially, h1 ↔ h3 was not in the whitelist (blocked). After adding the following to `access_control.py`:

```python
("10.0.0.1", "10.0.0.3"),
("10.0.0.3", "10.0.0.1"),
```

Re-running the controller and Mininet shows h1 can now ping h3 — demonstrating dynamic policy updates and regression validation.

---

## 🚪 Exiting Cleanly

```
mininet> exit
```
Then in Terminal 2:
```bash
sudo mn -c
```
Then Ctrl+C in Terminal 1 to stop POX.

---

## 📸 Screenshots

Screenshots are included in the `screenshots/` folder:
- Controller running
- Mininet topology (`nodes`, `net`)
- Allowed ping (h1 → h2)
- Blocked ping (h1 → h4)
- Controller logs (ALLOW/BLOCK messages)
- Flow table (`ovs-ofctl dump-flows s1`)
- iperf results
- Regression test before and after

---

## ✅ Results

- Successfully implemented SDN-based access control
- Unauthorized traffic (h4) blocked at flow level
- Flow rules dynamically installed via OpenFlow
- Latency and throughput validated using ping and iperf

---

## 🧠 Conclusion

This project demonstrates how SDN enables centralized, programmable network control. The POX controller acts as a software-defined firewall, enforcing access policies dynamically by installing OpenFlow rules on the switch. Unauthorized hosts are dropped at the data plane without any manual switch configuration.

---

## 📚 References
- [POX Controller Documentation](https://noxrepo.github.io/pox-doc/html/)
- [Mininet Walkthrough](http://mininet.org/walkthrough/)
- [OpenFlow 1.0 Specification](https://opennetworking.org/wp-content/uploads/2013/04/openflow-spec-v1.0.0.pdf)
- [Open vSwitch Documentation](https://docs.openvswitch.org/)

---

## 👨‍💻 Author
Rakshan S — PES1UG24CS365, PES University
