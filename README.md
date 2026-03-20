# DHCP Server
A functional network utility that implements a robust **Dynamic Host Configuration Protocol (DHCP)** engine within a virtualized Mininet infrastructure. This system demonstrates low-level packet engineering and seamless integration with Linux networking tools.


## Protocol Background
**Dynamic Host Configuration Protocol (DHCP)** is a network management protocol used to automate the process of configuring devices on IP networks. Instead of manually assigning static IP addresses to every device, this service dynamically manages a central pool of addresses.
The system facilitates the standard DORA exchange:

*    **Discovery**: The client broadcasts a request to find an available server.
*    **Offer**: The server responds with a proposed IP address (yiaddr) and configuration parameters.
*    **Request: The client formalizes its intent to use the offered address.
*    **Acknowledgement**: The server confirms the lease and updates its internal binding table.

## Network Architecture
The service is deployed on a custom software-defined networking (SDN) layer using the mytopo1.py specification.

```
graph TD
    subgraph "Mininet Virtual Fabric"
    S1[Virtual Switch]
    DHCP_Srv[DHCP Authority Node]
    C1[Client Node 1]
    C2[Client Node 2]
    Cn[Client Node n...]

    DHCP_Srv <--> S1
    C1 <--> S1
    C2 <--> S1
    Cn <--> S1
    end

    style DHCP_Srv fill:#f96,stroke:#333,stroke-width:2px
    style S1 fill:#fff,stroke:#333,stroke-dasharray: 5 5
```

## System Overview
This project serves as a robust middleware for dynamic network provisioning. By intercepting raw link-layer broadcasts, the engine manages the full DORA lifecycle to bridge isolated nodes into a unified network fabric.

Core Capabilities

*    **Dynamic Lease Engine**: Orchestrates a scalable pool of IPv4 addresses within the ```192.168.0.0/24 ``` subnet.
*    **Low-Level Packet Engineering**: Direct manipulation of BOOTP/DHCP headers, specifically optimizing the ```opcode``` and ```yiaddr``` fields for rapid client synchronization.
*    **Multi-Instance Scalability**: Architected to support simultaneous solicitation from a fleet of client nodes.
*    **Real-time Telemetry**: Instantaneous logging of MAC-to-IP bindings and handshake status.

## Deployment & Operations
### 1. Initialize the Fabric
Deploy the custom topology to establish the virtualized hardware and switching layer:

```
sudo mn --custom=mytopo1.py --topo=mytopo
```

### 2. Configure the Authority Interface
Initialize the server node with a static identity and define its routing reachability:

```
mininet> server ip address add 192.168.0.1/24 dev server-eth0
mininet> server ip route add default dev server-eth0
```

### 3. Launch the Service Engine
Access the server’s isolated namespace and execute the daemon:

```
mininet> xterm server
```
In the server terminal:

```
python3 dhserver.py
```

### 4. Client Provisioning
Initiate the DHCP handshake from the client nodes to verify the assignment logic:

```
mininet> client1 dhclient -4 -v client1-eth0
mininet> client2 dhclient -4 -v client2-eth0
```


##  Verification & Validation
A successful deployment yields the following audit logs, confirming the server's ability to parse protocol-specific headers and manage its internal state in real-time.

### Server-Side Telemetry (Stateful Audit Trail)
The daemon intercepts incoming broadcasts, validates the raw byte-level content, and executes the lease assignment:

```
[*] DHCP DISCOVER received from MAC: ea:6d:f8:69:af:a5
    [OPTION] Client requested specific IP: 192.168.0.24
[OFFER] Proposing IP: 192.168.0.24 (Hex: c0:a8:0:18)

[*] DHCP REQUEST received for IP: 192.168.0.24
[SUCCESS] Lease confirmed. IP 192.168.0.24 is now RESERVED in pool.
```



### Client-Side Confirmation
The client terminal will confirm the lease acquisition and interface configuration:
text
```
Listening on LPF/client1-eth0/00:00:00:00:00:01
Sending on   LPF/client1-eth0/00:00:00:00:00:01
DHCPDISCOVER on client1-eth0 to 255.255.255.255 port 67 interval 3
DHCPOFFER from 192.168.0.1
DHCPACK from 192.168.0.1
bound to 192.168.0.10 -- renewal in 300 seconds.
```

## Module Specification

| Component | Logic Structure | Functional Description |
| :--- | :--- | :--- |
| **Lease Manager** | `IPv4addrs` (Set) | Orchestrates a pool of 254 addresses; tracks and removes assigned IPs upon successful **ACK**. |
| **Packet Listener** | `s.recvfrom(1024)` | Utilizes a UDP socket bound to port 67 to intercept broadcast traffic within the namespace. |
| **Header Parser** | `msg[ind]` Offset Loop | Manually iterates through DHCP options to identify `dhcptype` and extract requested IP addresses. |
| **Offer Engine** | `if dhcptype == 1` | Constructs a binary `offer` packet, setting the **opcode** to `0x02` and injecting the assigned `yiaddr`. |
| **Acknowledge Engine**| `elif dhcptype == 3` | Finalizes the stateful lease by sending a `DHCP ACK` and confirming the client-server binding. |
| **Binding Logger** | `print()` / `format()` | Extracts hardware identifiers (MAC) and logs the successful IPv4 assignment to the console. |
