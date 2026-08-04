"""
===============================================================================
Project     : SafeAI
Module      : Network Scanner
Version     : 0.3.0

Author      : Ankit Raj
Mentor      : CG (ChatGPT)

Description :
Collects basic network information from the operating system.

Purpose :
To identify the computer's network identity before performing
advanced network analysis.

Inputs :
Windows Network Stack

Outputs :
- Hostname
- Local IP Address

Future Improvements :
- MAC Address
- Gateway
- DNS Servers
- Public IP
- Active Connections
- Listening Ports

===============================================================================
"""

# =============================================================================
# IMPORTS
# =============================================================================

import socket

# =============================================================================
# FUNCTIONS
# =============================================================================

def get_network_information():
    """
    Collects and displays basic network information.

    Returns:
        None
    """

    hostname = socket.gethostname()
    ip_address = socket.gethostbyname(hostname)

    print("=" * 60)
    print("                 SafeAI Network Scanner")
    print("=" * 60)

    print(f"Hostname       : {hostname}")
    print(f"Local IP       : {ip_address}")


# =============================================================================
# MAIN PROGRAM
# =============================================================================

if __name__ == "__main__":
    get_network_information()