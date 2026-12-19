import os
from datetime import datetime
from ipaddress import ip_address, ip_network

CONFIG_DIR = "configs"


def get_input(prompt, default=None):
    value = input(prompt).strip()
    return value if value else default


def valid_ip(value):
    try:
        ip_address(value)
        return True
    except ValueError:
        return False


def valid_mask(value):
    try:
        ip_network(f"0.0.0.0/{value}")
        return True
    except ValueError:
        return False


def get_ip(prompt):
    while True:
        value = input(prompt).strip()
        if valid_ip(value):
            return value
        print("Invalid IP address.")


def get_mask(prompt):
    while True:
        value = input(prompt).strip()
        if valid_mask(value):
            return value
        print("Invalid subnet mask or prefix.")


def get_number(prompt, minimum=1, maximum=4094):
    while True:
        try:
            value = int(input(prompt))
            if minimum <= value <= maximum:
                return value
        except ValueError:
            pass
        print(f"Enter a number between {minimum} and {maximum}.")


def get_device_config():
    print("\n=== DEVICE CONFIGURATION ===")

    hostname = get_input("Hostname: ", "CiscoDevice")
    enable_secret = get_input("Enable secret: ", "class")

    config = [
        f"hostname {hostname}",
        f"enable secret {enable_secret}",
        "service password-encryption",
        "no ip domain-lookup",
        "banner motd # Unauthorized access prohibited #"
    ]

    return config


def router_configuration():
    print("\n=== ROUTER CONFIGURATION ===")

    config = [
        "enable",
        "configure terminal"
    ]

    config.extend(get_device_config())

    while True:
        print("\nInterface Configuration")
        interface = get_input("Interface name (e.g. GigabitEthernet0/0): ")

        if not interface:
            break

        ip = get_ip("IP Address: ")
        mask = get_mask("Subnet Mask: ")

        config.extend([
            f"interface {interface}",
            f" ip address {ip} {mask}",
            " no shutdown",
            " exit"
        ])

        again = input("Add another interface? (y/n): ").lower()
        if again != "y":
            break

    if input("\nConfigure DHCP? (y/n): ").lower() == "y":
        network = get_ip("Network address: ")
        mask = get_mask("Subnet Mask: ")
        gateway = get_ip("Default Gateway: ")
        pool = get_input("DHCP Pool Name: ", "LAN_POOL")

        config.extend([
            f"ip dhcp excluded-address {gateway}",
            f"ip dhcp pool {pool}",
            f" network {network} {mask}",
            f" default-router {gateway}",
            " exit"
        ])

    if input("\nConfigure static route? (y/n): ").lower() == "y":
        destination = get_ip("Destination Network: ")
        mask = get_mask("Subnet Mask: ")
        next_hop = get_ip("Next Hop: ")

        config.append(
            f"ip route {destination} {mask} {next_hop}"
        )

    config.extend(["end", "write memory"])

    return config


def switch_configuration():
    print("\n=== SWITCH CONFIGURATION ===")

    config = [
        "enable",
        "configure terminal"
    ]

    config.extend(get_device_config())

    if input("\nConfigure VLAN? (y/n): ").lower() == "y":
        while True:
            vlan_id = get_number("VLAN ID (1-4094): ")
            vlan_name = get_input("VLAN Name: ", f"VLAN{vlan_id}")

            config.extend([
                f"vlan {vlan_id}",
                f" name {vlan_name}",
                " exit"
            ])

            if input("Add another VLAN? (y/n): ").lower() != "y":
                break

    if input("\nConfigure Access Port? (y/n): ").lower() == "y":
        interface = get_input(
            "Interface (e.g. FastEthernet0/1): "
        )
        vlan_id = get_number("VLAN ID: ")

        config.extend([
            f"interface {interface}",
            " switchport mode access",
            f" switchport access vlan {vlan_id}",
            " no shutdown",
            " exit"
        ])

    if input("\nConfigure Trunk Port? (y/n): ").lower() == "y":
        interface = get_input(
            "Interface (e.g. GigabitEthernet0/1): "
        )

        config.extend([
            f"interface {interface}",
            " switchport mode trunk",
            " no shutdown",
            " exit"
        ])

    config.extend(["end", "write memory"])

    return config


def save_configuration(config, device_type):
    os.makedirs(CONFIG_DIR, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{device_type}_{timestamp}.txt"
    filepath = os.path.join(CONFIG_DIR, filename)

    with open(filepath, "w", encoding="utf-8") as file:
        file.write("\n".join(config))

    print(f"\nConfiguration saved: {filepath}")


def preview_configuration(config):
    print("\n" + "=" * 45)
    print("          CONFIGURATION PREVIEW")
    print("=" * 45)

    for line in config:
        print(line)

    print("=" * 45)


def main():
    while True:
        print("\n" + "=" * 45)
        print("       CISCO CONFIGURATION GENERATOR")
        print("=" * 45)
        print("1. Router Configuration")
        print("2. Switch Configuration")
        print("3. Exit")
        print("=" * 45)

        choice = input("Choose an option: ").strip()

        if choice == "1":
            config = router_configuration()
            device_type = "router"

        elif choice == "2":
            config = switch_configuration()
            device_type = "switch"

        elif choice == "3":
            print("\nThank you for using Cisco Configuration Generator!")
            break

        else:
            print("Invalid choice.")
            continue

        preview_configuration(config)

        if input("\nSave configuration? (y/n): ").lower() == "y":
            save_configuration(config, device_type)
        else:
            print("Configuration was not saved.")


if __name__ == "__main__":
    main()