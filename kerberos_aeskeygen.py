#!/usr/bin/env python3
import argparse
import hashlib
import sys
import os
from Cryptodome.Cipher import AES

AES256_CONSTANT = bytes([
    0x6B,0x65,0x72,0x62,0x65,0x72,0x6F,0x73,
    0x7B,0x9B,0x5B,0x2B,0x93,0x13,0x2B,0x93,
    0x5C,0x9B,0xDC,0xDA,0xD9,0x5C,0x98,0x99,
    0xC4,0xCA,0xE4,0xDE,0xE6,0xD6,0xCA,0xE4
])

AES128_CONSTANT = bytes([
    0x6B,0x65,0x72,0x62,0x65,0x72,0x6F,0x73,
    0x7B,0x9B,0x5B,0x2B,0x93,0x13,0x2B,0x93
])

IV = b"\x00" * 16


def pbkdf2(password, salt, iterations=4096, dklen=32):
    return hashlib.pbkdf2_hmac(
        "sha1",
        password,
        salt,
        iterations,
        dklen
    )


def aes_encrypt(key, data):
    cipher = AES.new(key, AES.MODE_CBC, IV)
    return cipher.encrypt(data)


def derive_keys(password, salt):
    # PBKDF2
    aes256_key = pbkdf2(password, salt, 4096, 32)
    aes128_key = aes256_key[:16]

    # AES256 derivation
    part1 = aes_encrypt(aes256_key, AES256_CONSTANT)
    part2 = aes_encrypt(aes256_key, part1)
    aes256_final = part1[:16] + part2[:16]

    # AES128 derivation
    aes128_final = aes_encrypt(aes128_key, AES128_CONSTANT)

    return aes128_final, aes256_final

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-p", "--password")
    parser.add_argument("-f", "--file")
    parser.add_argument("-d", "--domain", required=True)
    parser.add_argument("-u", "--user", required=True)
    args = parser.parse_args()

    password = "" 
    file = args.file
        
    if file != None:
        if os.path.exists(file):
            f = open(file, "rb")
            password = f.read()
            f.close()
        else:
            print("File does not exist")
            sys.exit(1)
    else:
        password = args.password
        if password == None:
            print("Missing file or password")
            sys.exit(1)
        else:
            password = password.encode()

    domain = args.domain.upper()
    user = args.user


    #AD username format = uppercase realm + case sensitive username (e.g., TEST.LOCALusername, TEST.LOCALAdministrator)
    #e.g TEST.LOCALuser
    #AD hostname format = uppercase realm + the word host + lowercase hostname without the trailing '$' + . + lowercase realm
    #e.g TEST.LOCALhostwks1.test.local

    salt = ""

    if '$' in user:
        salt = domain + "host" + user[:-1].lower() + "." + domain.lower()
    else:
        salt = domain + user
    salt = salt.encode()
    print(salt)
    aes128, aes256 = derive_keys(password, salt)

    print(f"AES128: {aes128.hex()}")
    print(f"AES256: {aes256.hex()}")


if __name__ == "__main__":
    main()
