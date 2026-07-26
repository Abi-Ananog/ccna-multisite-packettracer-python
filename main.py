show_output = """
Interface              IP-Address      OK? Method Status                Protocol 
GigabitEthernet0/0     unassigned      YES manual up                    up 
GigabitEthernet0/0.10  10.10.10.254    YES manual up                    up 
GigabitEthernet0/0.20  10.10.20.254    YES manual up                    up 
GigabitEthernet0/1     10.0.0.1        YES manual up                    up 
GigabitEthernet0/2     unassigned      YES unset  administratively down down 
Vlan1                  unassigned      YES unset  administratively down down
"""

stp_output = """
VLAN0001
Spanning tree enabled protocol ieee
Root ID Priority 32769
Address 00D0.D317.998D
This bridge is the root
Hello Time 2 sec Max Age 20 sec Forward Delay 15 sec

Bridge ID Priority 32769 (priority 32768 sys-id-ext 1)
Address 00D0.D317.998D
Hello Time 2 sec Max Age 20 sec Forward Delay 15 sec
Aging Time 20

Interface Role Sts Cost Prio.Nbr Type
---------------- ---- --- --------- -------- --------------------------------
Fa0/24 Desg FWD 19 128.24 P2p

VLAN0010
Spanning tree enabled protocol ieee
Root ID Priority 32778
Address 00D0.D317.998D
This bridge is the root
Hello Time 2 sec Max Age 20 sec Forward Delay 15 sec

Bridge ID Priority 32778 (priority 32768 sys-id-ext 10)
Address 00D0.D317.998D
Hello Time 2 sec Max Age 20 sec Forward Delay 15 sec
Aging Time 20

Interface Role Sts Cost Prio.Nbr Type
---------------- ---- --- --------- -------- --------------------------------
Fa0/24 Desg FWD 19 128.24 P2p
Fa0/1 Desg FWD 19 128.1 P2p

VLAN0020
Spanning tree enabled protocol ieee
Root ID Priority 32788
Address 00D0.D317.998D
This bridge is the root
Hello Time 2 sec Max Age 20 sec Forward Delay 15 sec

Bridge ID Priority 32788 (priority 32768 sys-id-ext 20)
Address 00D0.D317.998D
Hello Time 2 sec Max Age 20 sec Forward Delay 15 sec
Aging Time 20

Interface Role Sts Cost Prio.Nbr Type
---------------- ---- --- --------- -------- --------------------------------
Fa0/24 Desg FWD 19 128.24 P2p
Fa0/2 Desg FWD 19 128.2 P2p

VLAN0999
Spanning tree enabled protocol ieee
Root ID Priority 33767
Address 00D0.D317.998D
This bridge is the root
Hello Time 2 sec Max Age 20 sec Forward Delay 15 sec

Bridge ID Priority 33767 (priority 32768 sys-id-ext 999)
Address 00D0.D317.998D
Hello Time 2 sec Max Age 20 sec Forward Delay 15 sec
Aging Time 20

Interface Role Sts Cost Prio.Nbr Type
---------------- ---- --- --------- -------- --------------------------------
Fa0/24 Desg FWD 19 128.24 P2p
"""

def parse_show_ip_int_brief(output):
    lines = output.strip().splitlines()
    # skip header line
    data_lines = lines[1:]

    interfaces = []
    for line in data_lines:
        parts = line.split()
        if len(parts) >= 5:
            iface = parts[0]
            ip = parts[1]
            status = parts[4]  # "up" or "down"
            interfaces.append((iface, ip, status))
    return interfaces

def parse_show_spanning_tree(output):
    lines = output.strip().splitlines()
    vlan = None
    summaries = []

    for line in lines:
        line = line.strip()
        if line.startswith("VLAN"):
            vlan = line   # e.g. VLAN0010
        elif line.startswith("Root ID"):
            parts = line.split()
            root_priority = parts[-1]
        elif line.startswith("Address") and "Root ID" not in line:
            # next line after Root ID has the root MAC
            root_mac = line.split()[-1]
        elif line.startswith("Fa") or line.startswith("Gi"):
            parts = line.split()
            if len(parts) >= 3:
                iface = parts[0]
                role = parts[1]
                state = parts[2]
                summaries.append((vlan, iface, role, state, root_priority, root_mac))

    return summaries

def main():
    interfaces = parse_show_ip_int_brief(show_output)
    print("=== Parsed interface status ===")
    for iface, ip, status in interfaces:
        if status.lower() == "up":
            print(f"{iface} - {ip} - {status}")
        else:
            print(f"{iface} - {ip} - {status}  <-- ALERT: interface not up")
    print("=== End ===\n")

    stp_summaries = parse_show_spanning_tree(stp_output)
    print("=== Spanning-tree summary ===")
    for vlan, iface, role, state, root_priority, root_mac in stp_summaries:
        print(f"{vlan}: {iface} role={role} state={state} (root prio={root_priority}, root MAC={root_mac})")
    print("=== End STP ===")

if __name__ == "__main__":
    main()