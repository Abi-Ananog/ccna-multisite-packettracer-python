# Multi‑Site Cisco Network with Python Analysis (Packet Tracer)

This project is a **simulated multi‑site enterprise network** built in Cisco Packet Tracer and enhanced with **Python‑based network analysis** running on a host PC inside the topology. It demonstrates CCNA‑level routing and switching, Layer 2 security, and early‑stage network automation skills.

---

## Topology overview

Logical topology (HQ + Branch):

## Network design and topology

### Sites and devices

- **Headquarters (HQ)**
  - 1 x Cisco 2911 router (`R1`)
  - 1 x Cisco 2960 switch (`S1`)
  - 2 x PCs (`PC-HQ1`, `PC-HQ2`)

- **Branch**
  - 1 x Cisco 2911 router (`R2`)
  - 1 x Cisco 2960 switch (`S2`)
  - 2 x PCs (`PC-B1`, `PC-B2`)



### Physical connectivity

- **HQ**
  - `PC-HQ1` → `S1 Fa0/1`
  - `PC-HQ2` → `S1 Fa0/2`
  - `S1 Fa0/24` → `R1 Gi0/0`

- **Branch**
  - `PC-B1` → `S2 Fa0/1`
  - `PC-B2` → `S2 Fa0/2`
  - `S2 Fa0/24` → `R2 Gi0/0`

- **WAN link**
  - `R1 Gi0/1` ↔ `R2 Gi0/1` (point‑to‑point link)

### IP addressing

- **HQ VLAN 10 – Users**
  - Network: `10.10.10.0/24`
  - Default gateway: `10.10.10.254` on `R1 Gi0/0.10`
  - Example host: `PC-HQ1` = `10.10.10.10/24`

- **HQ VLAN 20 – Servers**
  - Network: `10.10.20.0/24`
  - Default gateway: `10.10.20.254` on `R1 Gi0/0.20`
  - Example host: `PC-HQ2` = `10.10.20.10/24`

- **Branch LAN**
  - Network: `10.20.10.0/24`
  - Default gateway: `10.20.10.254` on `R2 Gi0/0`
  - Example hosts: `PC-B1` = `10.20.10.10/24`, `PC-B2` = `10.20.10.11/24`

- **WAN**
  - `R1 Gi0/1` = `10.0.0.1/30`
  - `R2 Gi0/1` = `10.0.0.2/30`

### Inter‑site routing

- On **R1** (HQ):

  ```text
  ip route 10.20.10.0 255.255.255.0 10.0.0.2
  ```

- On **R2** (Branch):

  ```text
  ip route 0.0.0.0 0.0.0.0 10.0.0.1
  ```

Result: full bidirectional connectivity between HQ VLANs and Branch LAN, validated with end‑to‑end pings between PCs.

---

## VLANs, trunking, and router‑on‑a‑stick

### HQ switch VLAN configuration (`S1`)

- VLAN 10 – Users
  - `Fa0/1` configured as an access port in VLAN 10.
- VLAN 20 – Servers
  - `Fa0/2` configured as an access port in VLAN 20.
- VLAN 999 – Parking lot (security isolation)
  - `Fa0/3–23` configured as access ports in VLAN 999 and administratively shut down to prevent unauthorized access.

### Trunk to the router

- `S1 Fa0/24`:

  ```text
  switchport mode trunk
  switchport nonegotiate
  ```

Carries VLAN 10, VLAN 20, and VLAN 999 between S1 and R1.

### Router‑on‑a‑stick on `R1`

- Physical interface `Gi0/0`:
  - IP address removed; used as a trunk.

- Sub‑interfaces:

  ```text
  interface GigabitEthernet0/0.10
   encapsulation dot1Q 10
   ip address 10.10.10.254 255.255.255.0

  interface GigabitEthernet0/0.20
   encapsulation dot1Q 20
   ip address 10.10.20.254 255.255.255.0
  ```

Result: inter‑VLAN routing between Users and Servers VLANs at HQ, with successful ping tests from VLAN 10 to VLAN 20 and from both VLANs to the Branch LAN.

---

## Layer 2 security and STP configuration

### Access‑port hardening

On **S1** and **S2**, PC access ports `Fa0/1–2` use:

```text
spanning-tree portfast
spanning-tree bpduguard enable
```

- PortFast: fast convergence for host devices.
- BPDU guard: protects against accidental or malicious switch loops on access ports.

### Parking‑lot VLAN (VLAN 999)

- Unused ports (`Fa0/3–23`) on S1 and S2:
  - Placed in VLAN 999
  - Configured as access ports and shut down

Purpose: if someone plugs into an unused port, they land in a dead, isolated VLAN with the port disabled, preventing unauthorized access.

### Spanning‑tree behaviour (S1)

`show spanning-tree` confirms:

- S1 is the **root bridge** for:
  - VLAN 1 (VLAN0001)
  - VLAN 10 (VLAN0010)
  - VLAN 20 (VLAN0020)
  - VLAN 999 (VLAN0999)
- Root priorities reflect VLAN ID via sys‑id‑ext (e.g., 32778 for VLAN 10, 32788 for VLAN 20, 33767 for VLAN 999).
- Interfaces such as `Fa0/24`, `Fa0/1`, and `Fa0/2` operate as **Designated ports in forwarding state** across the different VLANs.

This shows deliberate STP root control and clear understanding of port roles.

---

## Python network analysis (PC‑HQ2)

The project includes a Python 3 script (`main.py`) running in the **Programming** tab of `PC-HQ2` inside Packet Tracer. It operates on captured CLI outputs and provides a structured health and STP summary.

### Interface status parser (`show ip interface brief`)

- A sample `show ip interface brief` output from `R1` is stored in a multi‑line string (`show_output`).
- Function `parse_show_ip_int_brief()`:
  - Splits the output into lines.
  - Skips the header.
  - Parses each data line into:
    - Interface name (e.g., `GigabitEthernet0/0.10`)
    - IP address (e.g., `10.10.10.254`)
    - Status (e.g., `up` / `down`)
  - Returns a list of `(interface, ip, status)` tuples.

- In `main()`:
  - Prints a summary for each interface.
  - If status is `up`, it prints:

    ```text
    Gi0/0.10 - 10.10.10.254 - up
    ```

  - If status is anything else, it prints an explicit alert:

    ```text
    Gi0/0.1 - 10.0.0.1 - down  <-- ALERT: interface not up
    ```

This demonstrates automated health‑check logic similar to what’s used in real network monitoring and automation.

### Spanning‑tree parser (`show spanning-tree`)

- Real `show spanning-tree` output from `S1` covering VLAN 1, 10, 20 and 999 is stored in `stp_output`.
- Function `parse_show_spanning_tree()`:
  - Iterates through the output, tracking the current VLAN context (e.g., `VLAN0010`).
  - Extracts:
    - Root ID priority
    - Root MAC address
    - Per‑interface STP role and state (e.g., `Desg FWD` for Designated/Forwarding)
  - Produces summaries like:

    ```text
    VLAN0010: Fa0/1 role=Desg state=FWD (root prio=32778, root MAC=00D0.D317.998D)
    VLAN0020: Fa0/2 role=Desg state=FWD (root prio=32788, root MAC=00D0.D317.998D)
    ```

This shows understanding of STP root selection, VLAN‑specific priorities, and per‑port roles, expressed programmatically.

### Overall Python skills demonstrated

- Parsing Cisco IOS CLI output using Python (strings, lists, basic parsing).
- Implementing conditional logic to flag problematic interfaces.
- Summarising Layer 2 topology (STP) in a concise, readable format.
- Designing code that can be reused in real labs (GNS3/EVE‑NG or physical routers) once Telnet/SSH connectivity is available.

---

## How to use this project

1. Open the `.pkt` file in Cisco Packet Tracer to view the HQ + Branch topology.
2. Inspect router and switch configurations:
   - VLANs, router‑on‑a‑stick, static routing
   - Layer 2 security (PortFast, BPDU guard, parking‑lot VLAN)
   - STP root and port roles
3. On `PC-HQ2`, open the **Programming** tab:
   - Load `main.py`
   - Run the script to see:
     - Interface status summary with alerts for non‑up interfaces
     - Spanning‑tree summary per VLAN

This project is designed as a stepping stone: the same parsing logic can be connected to live Telnet/SSH sessions in more advanced environments to build full network automation tools.