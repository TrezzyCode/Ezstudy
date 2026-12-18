# Computer networks

| Topic | Common question types | Best template | Notes |
|---|---|---|---|
| Layered models: OSI and TCP/IP, encapsulation | concept, comparison | comparison table; flowchart of encapsulation | Name the data unit at each layer (frame, packet, segment). |
| Delay and throughput: transmission, propagation, queuing | calculation | step table | Keep units visible in every step (bits vs bytes, ms vs s). |
| Application layer: HTTP, DNS, SMTP | concept, trace | sequence diagram | DNS: iterative vs recursive resolution as two sequence diagrams. |
| TCP vs UDP | comparison | comparison table | |
| TCP connection setup and teardown | trace | sequence diagram; state diagram | Three-way handshake and four-way close with seq/ack values and states. |
| Reliable transfer: stop-and-wait, Go-Back-N, Selective Repeat | trace, calculation | sequence diagram with a lost packet | Window size limits relative to sequence-number space. |
| TCP flow and congestion control: slow start, congestion avoidance, fast retransmit | calculation, trace | step table of cwnd per RTT; line chart if needed | Variants (Tahoe, Reno) react differently to timeout vs triple duplicate ACK. |
| IP addressing, subnetting, CIDR | calculation | step table (binary of the mask and address) | Show the binary; most mistakes are in the borrow from the host part. |
| Routing: distance vector (Bellman–Ford), link state (Dijkstra) | trace, calculation | algorithm steps (`dijkstra`); custom `table` steps for distance vectors | |
| NAT, DHCP, ARP | concept, trace | sequence diagram | |
| Link layer: framing, CRC, Ethernet, CSMA/CD, switches | calculation, concept | step table for CRC long division | |
| Network security basics: symmetric/asymmetric keys, TLS handshake | concept | sequence diagram | |
