from socket import *
import random

DHCP_SERVER = ('', 67)
DHCP_CLIENT = ('255.255.255.255', 68)

# Create a UDP socket
s = socket(AF_INET, SOCK_DGRAM)

# Allow socket to broadcast messages
s.setsockopt(SOL_SOCKET, SO_BROADCAST, 1)

# Bind socket to the well-known port reserved for DHCP servers
s.bind(DHCP_SERVER)

IPv4addrs = set()
for i in range(255): #at the end of this for loop, have 10 random addresses in IPv4addrs.
	addr = '192.168.0.'+ str(i+2)	#str(randnums)
	IPv4addrs.add(addr)

macflag = 1
ip = None
while len(IPv4addrs) > 0:
	# Recieve a UDP message   (DHCP discover)
	msg, addr = s.recvfrom(1024)

	if macflag:
		# Print the client's MAC Address from the DHCP header
        mac_addr = ":".join(format(b, '02x') for b in msg[28:34])
        print(f"\n[*] DHCP DISCOVER received from MAC: {mac_addr}")
		for i in range(29, 34):
			print(":" + format(msg[i], 'x'), end = '')
		print()
		print()
		macflag = 0

	ind = 240
	dhcpmessage = -1
	reqip = None
	endind = -1
	while True:
		c = msg[ind]
		if int(c) == 53:
			dhcpmessageind = ind
			dhcptype = int(msg[ind+2])
		if int(c) == 50:
            req_ip_str = f"{msg[ind+2]}.{msg[ind+3]}.{msg[ind+4]}.{msg[ind+5]}"
            print(f"    [OPTION] Client requested specific IP: {req_ip_str}")
			reqip = msg[ind+2:ind+6]
		elif int(c) == 255:
			endind = ind
			break
		l = msg[ind+1]
		ind += l + 2

	#DHCP Offer
	if dhcptype == 1:
		for e in IPv4addrs:	#get new ipaddr
			newIPaddr = inet_aton(e)
			ip = e
			break
		if reqip is not None and reqip != bytes(4):	#if client requested an ip and it is a valid ip
			ipreq = '%d.%d.%d.%d' % (int(reqip[0]),int(reqip[1]),int(reqip[2]),int(reqip[3]))
			if ipreq in IPv4addrs:			#only give the ip if it exists in IPv4addrs
				newIPaddr = reqip
				ip = ipreq
        print(f"[OFFER] Proposing IP: {ip} (Hex: {newIPaddr.hex(':')})")

		assert dhcpmessageind != -1
		offer = bytes([0x02])		#1 request, 2 for reply
		offer += bytes(msg[1:16])
		offer += bytes(newIPaddr)
		offer += bytes(msg[20:dhcpmessageind])
		offer += bytes([0x35])		#option code 53
		offer += bytes([0x01])		#size of option
		offer += bytes([0x02])		#type OFFER
		offer += bytes(msg[dhcpmessageind+3:endind])	#options 
		offer += bytes([0x33])		#option code 51
		offer += bytes([0x04])		#size of option
		offer += bytes([0x00])		#type lease time 3600
		offer += bytes([0x00])		#type lease time 3600
		offer += bytes([0x00])		#type lease time 3600
		offer += bytes([0xfe])		#type lease time 3600
		offer += bytes(msg[endind:])	#type lease time 3600
		#offer should be all in bytes now

		print("Client's supposed IP Address is " + format(newIPaddr[0], 'x'), end = '')
		for i in range(1, 4):
			print(":" + format(newIPaddr[i], 'x'), end = '')
		print()

		# Send a UDP message (Broadcast)
		s.sendto(offer, DHCP_CLIENT)	#(DHCP Offer)

	#DHCP ACK
	elif dhcptype == 3 and ip is not None:
        print(f"[*] DHCP REQUEST received for IP: {ip}")
		ack = bytes([0x02])		#1 request, 2 for reply
		ack += bytes(msg[1:16])
		ack += bytes(offer[16:20])	#only come to ack once an request is made by a single client
		ack += bytes(msg[20:dhcpmessageind])
		ack += bytes([0x35])		#option code 53
		ack += bytes([0x01])		#size of option
		ack += bytes([0x05])		#type ACK
		ack += bytes(msg[dhcpmessageind+3:endind])	#options 
		ack += bytes([0x33])		#option code 51
		ack += bytes([0x04])		#size of option
		ack += bytes([0x00])		#type lease time 3600
		ack += bytes([0x00])		#type lease time 3600
		ack += bytes([0x00])		#type lease time 3600
		ack += bytes([0xfe])		#type lease time 3600
		ack += bytes(msg[endind:])	#type lease time 3600
		#offer should be all in bytes now

		# Send a UDP message (Broadcast)
		s.sendto(ack, DHCP_CLIENT)	#(DHCP Ack)

		print(f"[SUCCESS] Lease confirmed. IP {ip} is now RESERVED in pool.")
        print("-" * 50)
		IPv4addrs.remove(ip)	#ip addr is now taken
		ip = None
