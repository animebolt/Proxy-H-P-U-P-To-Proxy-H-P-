MITM Multi-Port Proxy Launcher
==============================

This tool launches multiple MITMProxy (mitmdump) instances, each using a
different proxy from `proxies.csv`. Every proxy line gets its own port,
and the script automatically logs the output in the format:

    PC_LOCAL_IP:PORT

Example:
    192.168.0.10:8891
    192.168.0.10:8892
    192.168.0.10:8893


------------------------------------------------------------
REQUIREMENTS
------------------------------------------------------------

• Python 3.8+
• mitmdump installed:
      pip install mitmproxy
• Windows, Linux, or macOS supported


------------------------------------------------------------
FILES
------------------------------------------------------------

main.py      → Main launcher script  
proxies.csv  → List of proxies, one per line  
output.csv   → Automatically generated; contains "PC_IP:PORT"  
README.txt   → This file


------------------------------------------------------------
SUPPORTED PROXY FORMATS
------------------------------------------------------------

You may place proxies in `proxies.csv` using ANY of the two formats:

1) user:pass@host:port
--------------------------------
Example:
    user123:passABC@51.79.152.42:6999


2) host:port:user:pass
--------------------------------
Example:
    51.79.152.42:6999:user123:passABC


The script automatically detects the format and parses it.


------------------------------------------------------------
PORT ASSIGNMENT LOGIC
------------------------------------------------------------

Ports are assigned based on the line number in `proxies.csv`:

• Line 1 → port 8891  
• Line 2 → port 8892  
• Line 3 → port 8893  
• Line N → 8890 + N

So 8891 is always the first proxy port.


------------------------------------------------------------
OUTPUT FORMAT (output.csv)
------------------------------------------------------------

Each launched port is logged as:

    PC_LOCAL_IP:PORT

Example output:
    192.168.1.55:8891
    192.168.1.55:8892

This allows automated tools to know exactly where each MITM proxy is running.


------------------------------------------------------------
HOW TO USE
------------------------------------------------------------

1. Install mitmproxy:
       pip install mitmproxy

2. Add your proxies into `proxies.csv`

   Examples:
       AThI05RkZEtbu5Ph:dylxG3xT9wrDjNRA@geo-dc.floppydata.com:10080
       51.79.152.42:6999:user352620571-1764076567:a4c9759ca8

3. Run the script:
       python main.py

4. The script launches multiple mitmdump processes:
       Listening at *:8891
       Listening at *:8892
       Listening at *:8893
       ...

5. Check `output.csv` to see the final endpoints:
       192.168.0.55:8891
       192.168.0.55:8892


------------------------------------------------------------
NOTES
------------------------------------------------------------

• mitmdump runs in the background (non-blocking).
• Passwords are NOT shown in terminal output (redacted).
• Ports auto-increment depending on the number of proxies.


------------------------------------------------------------
SUPPORT
------------------------------------------------------------

Need more features?

• Auto-rotate proxies  
• Auto-test proxy speed  
• Generate 100+ ports auto  
• System service (Windows .bat or Linux systemd)

Just ask and additional functionality can be added.

