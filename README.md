# Kerberos AES Key Generator

This is a python implementation from this powershell implementation: https://gist.github.com/Kevin-Robertson/9e0f8bfdbf4c1e694e6ff4197f0a4372
I added some logic to differ from user and machine accounts to automaticly use the correct salt. This script can be useful for kerberos only environments.

---

## Features

* Derives:

  * AES128 Kerberos key
  * AES256 Kerberos key
* Supports:

  * Plaintext passwords
  * Passwords from files
* Handles:

  * User account salts
  * Machine account salts (`HOSTNAME$`)
* Uses:

  * PBKDF2-HMAC-SHA1
  * Kerberos-compatible AES key derivation

---

## Requirements

* Python 3.8+
* PyCryptodome

Install dependencies:

```bash
pip install pycryptodome
```

---

## Usage

```bash
python3 kerberos_keygen.py -d DOMAIN.LOCAL -u username -p 'Password123!'
```

### Arguments

| Argument           | Description                    |
| ------------------ | ------------------------------ |
| `-d`, `--domain`   | Kerberos realm / AD domain     |
| `-u`, `--user`     | Username or machine account    |
| `-p`, `--password` | Plaintext password             |
| `-f`, `--file`     | File containing password bytes |

---

## Examples

### User Account

```bash
python3 kerberos_keygen.py \
    -d TEST.LOCAL \
    -u Administrator \
    -p 'Summer2025!'
```

Example output:

```text
b'TEST.LOCALAdministrator'
AES128: 2d4b1d8f2b6f0c3f5f1a6f2a92cb4e2a
AES256: 9d3a7f9c54f0d52b77df91baf52b6cfc1d9f4d7ef8d72c4f14a7f95bcd2c1d55
```

---

### Machine Account

Machine accounts must include the trailing `$`.

```bash
python3 kerberos_keygen.py \
    -d TEST.LOCAL \
    -u WKS1$ \
    -p 'MachinePassword!'
```

Generated salt format:

```text
TEST.LOCALhostwks1.test.local
```

---

### Password From File

```bash
python3 kerberos_keygen.py \
    -d TEST.LOCAL \
    -u user1 \
    -f password.bin
```

---

## Salt Generation Logic

### User Accounts

Format:

```text
REALM + username
```

Example:

```text
TEST.LOCALAdministrator
```

---

### Machine Accounts

Format:

```text
REALM + "host" + lowercase_hostname + "." + lowercase_realm
```

Example:

```text
TEST.LOCALhostwks1.test.local
```

---

## How It Works

The script performs:

1. PBKDF2-HMAC-SHA1 with:

   * 4096 iterations
2. AES key derivation
3. Kerberos AES128/AES256 key generation

The implementation follows Kerberos string-to-key derivation behavior used in Active Directory environments.

---

## Security Notes

* This tool handles plaintext passwords directly.
* Avoid using it on shared systems.
* Be careful when storing passwords in files or shell history.
* Intended for authorized security testing, interoperability, and research.

---

## Example Workflow

Generate Kerberos AES keys for a service account:

```bash
python3 kerberos_keygen.py \
    -d CORP.LOCAL \
    -u svc_sql \
    -p 'SuperSecretPassword!'
```

Use the generated keys with Kerberos tooling that accepts raw AES keys.

---

## License

MIT License

---

## Disclaimer

This project is intended for educational purposes, authorized security testing, and interoperability research only. Unauthorized use against systems you do not own or have permission to test may violate laws or organizational policies.
