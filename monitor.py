# ============================================================
# ENHANCED WEBSITE SECURITY MONITOR
# ============================================================
# FEATURES:
# - GUI
# - Discord webhook embeds
# - @everyone for CRITICAL exploits
# - Detailed exploit analysis
# - Exploit source URL detection
# - Hidden iframe detection
# - Obfuscated payload detection
# - Suspicious redirects
# - Security header analysis
# - SSL monitoring
# - Port monitoring
# - HTML change detection
# - Real-time logs
# - Exploit severity system
#
# INSTALL:
# pip install aiohttp colorama
#
# RUN:
# python monitor.py
#
# ============================================================

import tkinter as tk
from tkinter.scrolledtext import ScrolledText
import asyncio
import threading
import aiohttp
import ssl
import socket
import hashlib
import os
import time
import re
from datetime import datetime
from colorama import init

init(autoreset=True)

# ============================================================
# CONFIG
# ============================================================

WEBHOOK_URL = "https://discord.com/api/webhooks/1502820114897178634/YBr765Zimr9ipkBayE4q2Ctbx0NawK8VIWFcCazNuyYo9lIjIlgOAqoVpYer7XmrKMyq"

TARGETS = [
    "https://www.dashmetry.com"
]

CHECK_INTERVAL = 10

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BASE_DIR, "monitor_logs.txt")

# ============================================================
# EXPLOIT DATABASE
# ============================================================

EXPLOIT_PATTERNS = {

    "JavaScript Injection": {
        "severity": "HIGH",
        "patterns": [
            "eval(",
            "document.cookie",
            "settimeout(",
            "setinterval(",
            "window.location="
        ]
    },

    "XSS Injection": {
        "severity": "CRITICAL",
        "patterns": [
            "<script>",
            "onerror=",
            "onload=",
            "javascript:",
            "innerhtml"
        ]
    },

    "Obfuscated Payload": {
        "severity": "HIGH",
        "patterns": [
            "base64",
            "fromcharcode",
            "atob(",
            "btoa(",
            "\\x"
        ]
    },

    "SQL Injection": {
        "severity": "CRITICAL",
        "patterns": [
            "' or 1=1",
            "union select",
            "drop table",
            "information_schema",
            "--"
        ]
    },

    "Suspicious Payload": {
        "severity": "CRITICAL",
        "patterns": [
            "payload",
            "inject",
            "exploit",
            "malware",
            "backdoor",
            "shell"
        ]
    }
}

# ============================================================
# GLOBALS
# ============================================================

running = False
log_history = []
content_hashes = {}

# ============================================================
# GUI
# ============================================================

root = tk.Tk()
root.title("Enhanced Security Monitor")
root.geometry("1200x720")
root.configure(bg="#0d1117")

title = tk.Label(
    root,
    text="ENHANCED WEBSITE SECURITY MONITOR",
    font=("Consolas", 20, "bold"),
    fg="#00ff99",
    bg="#0d1117"
)

title.pack(pady=10)

log_box = ScrolledText(
    root,
    bg="#161b22",
    fg="#00ff99",
    font=("Consolas", 10),
    insertbackground="white"
)

log_box.pack(fill="both", expand=True, padx=10, pady=10)

# ============================================================
# LOGGING
# ============================================================

def add_log(text):

    timestamp = datetime.now().strftime("%H:%M:%S")

    full = f"[{timestamp}] {text}"

    print(full)

    log_history.append(full)

    try:
        log_box.insert(tk.END, full + "\n")
        log_box.see(tk.END)
    except:
        pass

    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(full + "\n")
    except:
        pass

# ============================================================
# DISCORD EMBEDS
# ============================================================

async def send_embed(
    title,
    description,
    color=65280,
    ping_everyone=False
):

    if (
        not WEBHOOK_URL
        or "PASTE_DISCORD_WEBHOOK_HERE" in WEBHOOK_URL
    ):
        return

    embed = {
        "title": title,
        "description": description,
        "color": color,
        "footer": {
            "text": "Enhanced Security Monitor"
        },
        "timestamp": datetime.utcnow().isoformat(),
        "fields": [
            {
                "name": "Target",
                "value": "dashmetry.com",
                "inline": True
            },
            {
                "name": "Mode",
                "value": "Exploit Priority",
                "inline": True
            },
            {
                "name": "Status",
                "value": "ACTIVE",
                "inline": True
            }
        ]
    }

    payload = {
        "username": "Security Monitor",
        "embeds": [embed]
    }

    if ping_everyone:
        payload["content"] = "@everyone"

    try:

        async with aiohttp.ClientSession() as session:

            await session.post(
                WEBHOOK_URL,
                json=payload
            )

    except Exception as e:

        add_log(f"Webhook Error: {e}")

# ============================================================
# UTILITIES
# ============================================================

def hash_html(content):

    return hashlib.sha256(
        content.encode()
    ).hexdigest()

def ssl_expiry(host):

    try:

        ctx = ssl.create_default_context()

        with socket.create_connection(
            (host, 443),
            timeout=5
        ) as sock:

            with ctx.wrap_socket(
                sock,
                server_hostname=host
            ) as ssock:

                cert = ssock.getpeercert()

        expires = cert["notAfter"]

        expire_date = datetime.strptime(
            expires,
            "%b %d %H:%M:%S %Y %Z"
        )

        return (
            expire_date - datetime.utcnow()
        ).days

    except:

        return None

async def port_check(host, port):

    try:

        reader, writer = await asyncio.wait_for(
            asyncio.open_connection(host, port),
            timeout=5
        )

        writer.close()
        await writer.wait_closed()

        return True

    except:

        return False

# ============================================================
# EXPLOIT ANALYSIS
# ============================================================

async def analyze_exploits(url, html):

    findings = []

    lower_html = html.lower()

    # ========================================================
    # PATTERN ANALYSIS
    # ========================================================

    for exploit_name, exploit_data in EXPLOIT_PATTERNS.items():

        severity = exploit_data["severity"]
        patterns = exploit_data["patterns"]

        matched = []

        for pattern in patterns:

            if pattern.lower() in lower_html:

                matched.append(pattern)

        if matched:

            findings.append({
                "type": exploit_name,
                "severity": severity,
                "patterns": matched
            })

    # ========================================================
    # HIDDEN IFRAMES
    # ========================================================

    hidden_iframes = re.findall(
        r"<iframe.*?display\s*:\s*none",
        lower_html
    )

    if hidden_iframes:

        findings.append({
            "type": "Hidden Iframe",
            "severity": "HIGH",
            "patterns": [
                "Hidden iframe detected"
            ]
        })

    # ========================================================
    # SUSPICIOUS SCRIPT SOURCES
    # ========================================================

    script_sources = re.findall(
        r'<script[^>]+src=["\']([^"\']+)["\']',
        html,
        re.IGNORECASE
    )

    suspicious_scripts = []

    for src in script_sources:

        if (
            "cdn" not in src.lower()
            and "google" not in src.lower()
            and "cloudflare" not in src.lower()
        ):

            suspicious_scripts.append(src)

    if suspicious_scripts:

        findings.append({
            "type": "Suspicious External Script",
            "severity": "HIGH",
            "patterns": suspicious_scripts
        })

    # ========================================================
    # LARGE ENCODED PAYLOADS
    # ========================================================

    encoded_payloads = re.findall(
        r"[A-Za-z0-9+/]{200,}",
        html
    )

    if encoded_payloads:

        findings.append({
            "type": "Encoded Payload",
            "severity": "CRITICAL",
            "patterns": [
                f"{len(encoded_payloads)} encoded payload(s)"
            ]
        })

    return findings

# ============================================================
# WEBSITE MONITOR
# ============================================================

async def monitor_site(url):

    global running

    while running:

        try:

            start = time.perf_counter()

            timeout = aiohttp.ClientTimeout(
                total=10
            )

            async with aiohttp.ClientSession(
                timeout=timeout
            ) as session:

                async with session.get(url) as response:

                    elapsed = round(
                        (
                            time.perf_counter()
                            - start
                        ) * 1000,
                        2
                    )

                    html = await response.text(
                        errors="ignore"
                    )

                    status = response.status

                    add_log(
                        f"{url} | "
                        f"STATUS {status} | "
                        f"{elapsed}ms"
                    )

                    # ====================================================
                    # CONTENT HASH
                    # ====================================================

                    current_hash = hash_html(html)

                    if url in content_hashes:

                        if (
                            content_hashes[url]
                            != current_hash
                        ):

                            msg = (
                                f"Website content changed\n\n"
                                f"URL: {url}"
                            )

                            add_log(msg)

                            await send_embed(
                                "CONTENT CHANGE",
                                msg,
                                16753920
                            )

                    content_hashes[url] = current_hash

                    # ====================================================
                    # EXPLOIT ANALYSIS
                    # ====================================================

                    findings = await analyze_exploits(
                        url,
                        html
                    )

                    for finding in findings:

                        exploit_type = finding["type"]
                        severity = finding["severity"]
                        patterns = finding["patterns"]

                        color = 16753920
                        ping = False

                        if severity == "HIGH":
                            color = 16753920

                        if severity == "CRITICAL":
                            color = 16711680
                            ping = True

                        detailed = (
                            f"🚨 EXPLOIT DETECTED\n\n"
                            f"TYPE: {exploit_type}\n"
                            f"SEVERITY: {severity}\n"
                            f"TARGET: {url}\n\n"
                            f"DETECTED INDICATORS:\n"
                        )

                        for p in patterns:

                            detailed += f"• {p}\n"

                        detailed += (
                            f"\n"
                            f"HTTP STATUS: {status}\n"
                            f"RESPONSE TIME: {elapsed}ms\n"
                            f"HTML SIZE: {len(html)} bytes\n"
                            f"SCRIPT COUNT: "
                            f"{html.lower().count('<script')}\n"
                            f"SCAN TIME: {datetime.now()}\n"
                        )

                        # ====================================================
                        # ATTEMPT TO FIND SOURCE LOCATION
                        # ====================================================

                        for p in patterns:

                            try:

                                location = html.lower().find(
                                    str(p).lower()
                                )

                                if location != -1:

                                    snippet_start = max(
                                        0,
                                        location - 120
                                    )

                                    snippet_end = min(
                                        len(html),
                                        location + 120
                                    )

                                    snippet = html[
                                        snippet_start:
                                        snippet_end
                                    ]

                                    detailed += (
                                        f"\nPOSSIBLE SOURCE:\n"
                                        f"```html\n"
                                        f"{snippet[:700]}\n"
                                        f"```"
                                    )

                                    break

                            except:
                                pass

                        add_log(
                            f"[{severity}] "
                            f"{exploit_type}"
                        )

                        await send_embed(
                            f"SECURITY ALERT: "
                            f"{exploit_type}",
                            detailed,
                            color,
                            ping_everyone=ping
                        )

                    # ====================================================
                    # SECURITY HEADERS
                    # ====================================================

                    headers = response.headers

                    important_headers = [
                        "Content-Security-Policy",
                        "X-Frame-Options",
                        "Strict-Transport-Security",
                        "Referrer-Policy"
                    ]

                    missing = []

                    for header in important_headers:

                        if header not in headers:

                            missing.append(header)

                    if missing:

                        msg = (
                            "Missing Security Headers\n\n"
                        )

                        for h in missing:

                            msg += f"• {h}\n"

                        add_log(msg)

                    # ====================================================
                    # SERVER TECH
                    # ====================================================

                    server = headers.get(
                        "Server",
                        "Unknown"
                    )

                    powered = headers.get(
                        "X-Powered-By",
                        "Unknown"
                    )

                    add_log(
                        f"SERVER: {server} | "
                        f"POWERED BY: {powered}"
                    )

                    # ====================================================
                    # SSL
                    # ====================================================

                    host = url.split("//")[1]

                    ssl_days = ssl_expiry(host)

                    if (
                        ssl_days is not None
                        and ssl_days < 30
                    ):

                        msg = (
                            f"SSL expires in "
                            f"{ssl_days} days"
                        )

                        await send_embed(
                            "SSL WARNING",
                            msg,
                            16753920
                        )

                    # ====================================================
                    # PORTS
                    # ====================================================

                    for port in [80, 443]:

                        result = await port_check(
                            host,
                            port
                        )

                        if not result:

                            msg = (
                                f"Port {port} closed"
                            )

                            await send_embed(
                                "PORT ALERT",
                                msg,
                                16711680
                            )

                    # ====================================================
                    # LIVE UPDATE
                    # ====================================================

                    update_msg = (
                        f"🌐 URL: {url}\n"
                        f"📡 STATUS: {status}\n"
                        f"⚡ RESPONSE: {elapsed}ms\n"
                        f"📄 HTML SIZE: {len(html)}\n"
                        f"🧠 EXPLOITS FOUND: "
                        f"{len(findings)}\n"
                        f"🕒 TIME: {datetime.now()}"
                    )

                    await send_embed(
                        "LIVE SECURITY UPDATE",
                        update_msg,
                        5763719
                    )

        except Exception as e:

            msg = f"Monitor Failure\n\n{e}"

            add_log(msg)

            await send_embed(
                "CRITICAL ERROR",
                msg,
                16711680,
                ping_everyone=True
            )

        await asyncio.sleep(CHECK_INTERVAL)

# ============================================================
# START / STOP
# ============================================================

def run_async_loop():

    asyncio.run(start_monitoring())

async def start_monitoring():

    await send_embed(
        "MONITOR STARTED",
        (
            "Enhanced exploit monitoring started.\n\n"
            "Target: dashmetry.com\n"
            "Mode: Exploit Priority\n"
            "Update Interval: 10 seconds"
        ),
        65280
    )

    tasks = []

    for target in TARGETS:

        tasks.append(
            asyncio.create_task(
                monitor_site(target)
            )
        )

    await asyncio.gather(*tasks)

def start_monitor():

    global running

    if running:
        return

    running = True

    add_log("MONITOR STARTED")

    thread = threading.Thread(
        target=run_async_loop,
        daemon=True
    )

    thread.start()

def stop_monitor():

    global running

    running = False

    add_log("MONITOR STOPPED")

    async def send_stop():

        await send_embed(
            "MONITOR STOPPED",
            (
                f"Logs Collected: "
                f"{len(log_history)}\n"
                f"Ended: {datetime.now()}"
            ),
            16711680
        )

    threading.Thread(
        target=lambda:
        asyncio.run(send_stop()),
        daemon=True
    ).start()

# ============================================================
# LOGS
# ============================================================

def open_logs():

    try:

        if not os.path.exists(LOG_FILE):

            with open(LOG_FILE, "w") as f:
                f.write("")

        os.startfile(LOG_FILE)

    except Exception as e:

        add_log(f"Could not open logs: {e}")

# ============================================================
# BUTTONS
# ============================================================

button_frame = tk.Frame(
    root,
    bg="#0d1117"
)

button_frame.pack(pady=10)

start_btn = tk.Button(
    button_frame,
    text="START",
    bg="#00aa55",
    fg="white",
    width=18,
    height=2,
    command=start_monitor
)

start_btn.grid(row=0, column=0, padx=10)

stop_btn = tk.Button(
    button_frame,
    text="STOP",
    bg="#aa0000",
    fg="white",
    width=18,
    height=2,
    command=stop_monitor
)

stop_btn.grid(row=0, column=1, padx=10)

logs_btn = tk.Button(
    button_frame,
    text="LOGS",
    bg="#3333aa",
    fg="white",
    width=18,
    height=2,
    command=open_logs
)

logs_btn.grid(row=0, column=2, padx=10)

add_log("Enhanced Security Monitor Ready")

root.mainloop()