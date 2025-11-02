import os
import subprocess
import sys
import re
from termcolor import colored

def extract_domains(input_file, output_file):
    """Extract domains from URLs in a file and save cleaned list."""
    with open(input_file, "r") as f:
        lines = f.readlines()
    
    domains = set()
    for line in lines:
        match = re.search(r"https?://([^/:]+)", line)
        if match:
            domain = match.group(1).split("?")[0]
            domains.add(domain)
    
    with open(output_file, "w") as f:
        f.write("\n".join(domains) + "\n")


def run_subdominator(domain, output_file):
    """Run Subdominator tool to gather passive subdomains."""
    print(colored(f"[*] Running Subdominator for {domain}...", "yellow"))
    cmd = f"subdominator -d {domain} -o {output_file}"
    subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    if os.path.exists(output_file):
        with open(output_file, "r") as f:
            subdomains = set(f.read().splitlines())
            print(colored(f"[+] Found {len(subdomains)} subdomains (Passive)", "green"))
    else:
        subdomains = set()
    return subdomains


def run_subprober(input_file, output_file, threads=50):
    """Run Subprober tool to identify live subdomains."""
    print(colored(f"[*] Running Subprober ({threads} Threads)...", "yellow"))

    # ✅ Fixed comma-separated list for valid status codes
    valid_codes = "200,201,202,204,301,302,304,307,308,403,500,504,401,407"
    cmd = f"subprober -f {input_file} -o {output_file} -c {threads} -nc -mc {valid_codes}"
    subprocess.run(cmd, shell=True)

    extracted_output = "clean_final_subdomains.txt"
    extract_domains(output_file, extracted_output)
    
    if os.path.exists(extracted_output):
        with open(extracted_output, "r") as f:
            valid_subdomains = set(f.read().splitlines())
            print(colored(f"[+] Found {len(valid_subdomains)} live subdomains", "green"))
    else:
        valid_subdomains = set()
    return valid_subdomains


def main():
    """Main workflow for subdomain discovery and validation."""
    user_input = input(colored("[?] Enter a domain or press Enter to use a file: ", "cyan"))
    
    if user_input.strip():
        domains = [user_input.strip()]
    else:
        file_name = input(colored("[?] Enter the filename containing domains: ", "cyan"))
        if not os.path.exists(file_name):
            print(colored("[!] File not found!", "red"))
            sys.exit(1)
        with open(file_name, "r") as f:
            domains = [line.strip() for line in f if line.strip()]
    
    all_subdomains = set()
    for domain in domains:
        subdomains = run_subdominator(domain, f"{domain}_passive.txt")
        all_subdomains.update(subdomains)
    
    with open("all_subdomains.txt", "w") as f:
        f.write("\n".join(all_subdomains) + "\n")
    
    valid_subdomains = run_subprober("all_subdomains.txt", "final_subdomains.txt")
    
    print(colored(f"[+] Final Subdomains Count: {len(valid_subdomains)}", "blue"))
    
    # Save and clean up
    os.rename("final_subdomains.txt", "final_output.txt")
    
    cleanup_files = ["all_subdomains.txt", "clean_final_subdomains.txt"]
    for domain in domains:
        cleanup_files.append(f"{domain}_passive.txt")
    
    for file in cleanup_files:
        if os.path.exists(file):
            os.remove(file)
    
    print(colored("[+] Final results saved in final_output.txt", "green"))


if __name__ == "__main__":
    main()
