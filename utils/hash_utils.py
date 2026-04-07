import hashlib


def calculate_file_hashes(filepath):
    hashes = {
        "MD5": "",
        "SHA1": "",
        "SHA256": ""
    }

    try:
        with open(filepath, "rb") as f:
            file_data = f.read()

            hashes["MD5"] = hashlib.md5(file_data).hexdigest()
            hashes["SHA1"] = hashlib.sha1(file_data).hexdigest()
            hashes["SHA256"] = hashlib.sha256(file_data).hexdigest()

        return hashes

    except Exception as e:
        return {"error": str(e)}