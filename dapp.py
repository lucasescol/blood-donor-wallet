import json
from os import environ
import logging
import time
import requests

logging.basicConfig(level="INFO")
logger = logging.getLogger(__name__)

rollup_server = environ["ROLLUP_HTTP_SERVER_URL"]
logger.info(f"HTTP rollup_server url is {rollup_server}")

TOKENS = []
DONORS = []
BLOOD_BANKS = []

VALID_BLOOD_TYPES = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]

BLOOD_COMPATIBILITY = {
    "A+": ["A+", "A-", "O+", "O-"],
    "A-": ["A-", "O-"],
    "B+": ["B+", "B-", "O+", "O-"],
    "B-": ["B-", "O-"],
    "AB+": ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"],
    "AB-": ["A-", "B-", "AB-", "O-"],
    "O+": ["O+", "O-"],
    "O-": ["O-"]
}


def post(endpoint, json):
    response = requests.post(f"{rollup_server}/{endpoint}", json=json)
    logger.info(f"Received {endpoint} status {response.status_code} body {response.content}")

def hex2str(h):
    return bytes.fromhex(h[2:]).decode("utf-8")

def str2hex(s):
    return "0x" + s.encode("utf-8").hex()

def generate_token_id():
    return f"10{int(time.time())}{len(TOKENS)+1}"

def generate_donor_id():
    return f"D{int(time.time())}{len(DONORS)+1}"

def generate_blood_bank_id():
    return f"BB{int(time.time())}{len(BLOOD_BANKS)+1}"

def check_token_validity(token):
    current_time = int(time.time())
    return current_time < token["expiry"]

def validate_blood_type(blood_type):
    return blood_type in VALID_BLOOD_TYPES

def validate_donor_data(donor_data):
    required_fields = ["name", "cpf", "blood_type", "birth_date", "phone", "email"]
    for field in required_fields:
        if field not in donor_data or not donor_data[field]:
            return False, f"Required field is missing: {field}"
    
    if not validate_blood_type(donor_data["blood_type"]):
        return False, f"Invalid blood type: {donor_data['blood_type']}"
    
    if any(donor["cpf"] == donor_data["cpf"] for donor in DONORS):
        return False, "CPF already registered"
    
    return True, "Valid data"

def findDonorByCPF(cpf):
    for donor in DONORS:
        if donor["cpf"] == cpf:
            return donor
    return None

def validate_blood_bank_data(bank_data):
    required_fields = ["name", "cnpj", "address", "phone", "email"]
    for field in required_fields:
        if field not in bank_data or not bank_data[field]:
            return False, f"Required field is missing: {field}"
    
    if any(bank["cnpj"] == bank_data["cnpj"] for bank in BLOOD_BANKS):
        return False, "CNPJ already registered"
    
    return True, "Valid data"

def action_donation(donor_cpf, issued_by):
    expiry = int(time.time()) + 60*60*24*360
    donor = findDonorByCPF(donor_cpf)
    
    if not donor:
        post("report", {"payload": str2hex(f"Donor with CPF {donor_cpf} not found")})
        return "reject"
    
    token = {
        "id": generate_token_id(),
        "donor": donor_cpf,
        "issued_by": issued_by,
        "issued_at": int(time.time()),
        "expiry": expiry
    }
    TOKENS.append(token)
    post("notice", {"payload": str2hex(f"Token {token['id']} emitted for {donor['name']} valid until {expiry}")})
    return "accept"

def action_register_donor(donor_data, registered_by):
    is_valid, message = validate_donor_data(donor_data)
    if not is_valid:
        post("report", {"payload": str2hex(f"Error registering donor: {message}")})
        return "reject"
    
    donor = {
        "id": generate_donor_id(),
        "name": donor_data["name"],
        "cpf": donor_data["cpf"],
        "blood_type": donor_data["blood_type"],
        "birth_date": donor_data["birth_date"],
        "phone": donor_data["phone"],
        "email": donor_data["email"],
        "address": donor_data.get("address", ""),
        "emergency_contact": donor_data.get("emergency_contact", ""),
        "medical_conditions": donor_data.get("medical_conditions", []),
        "last_donation": donor_data.get("last_donation", None),
        "registered_by": registered_by,
        "registered_at": int(time.time()),
        "active": True
    }
    
    DONORS.append(donor)
    post("notice", {"payload": str2hex(f"Donor {donor['name']} registered successfully. ID: {donor['id']}")})
    return "accept"

def action_register_blood_bank(bank_data, registered_by):
    is_valid, message = validate_blood_bank_data(bank_data)
    if not is_valid:
        post("report", {"payload": str2hex(f"Error registering blood bank: {message}")})
        return "reject"
    
    blood_bank = {
        "id": generate_blood_bank_id(),
        "name": bank_data["name"],
        "cnpj": bank_data["cnpj"],
        "address": bank_data["address"],
        "phone": bank_data["phone"],
        "email": bank_data["email"],
        "registered_by": registered_by,
        "registered_at": int(time.time()),
        "active": True
    }
    
    BLOOD_BANKS.append(blood_bank)
    post("notice", {"payload": str2hex(f"Blood bank {blood_bank['name']} registered successfully. ID: {blood_bank['id']}")})
    return "accept"

def action_list_donors():
    active_donors = [donor for donor in DONORS if donor["active"]]
    post("notice", {"payload": str2hex(json.dumps(active_donors))})
    return "accept"

def action_list_blood_banks():
    active_banks = [bank for bank in BLOOD_BANKS if bank["active"]]
    post("notice", {"payload": str2hex(json.dumps(active_banks))})
    return "accept"

def action_list_tokens():
    post("notice", {"payload": str2hex(json.dumps(TOKENS))})
    return "accept"

def action_search_donors_by_blood_type(blood_type):
    if not validate_blood_type(blood_type):
        post("report", {"payload": str2hex(f"Blood type invalid: {blood_type}")})
        return "reject"
    
    compatible_donors = []
    for donor in DONORS:
        if donor["active"] and donor["blood_type"] in BLOOD_COMPATIBILITY[blood_type]:
            compatible_donors.append({
                "id": donor["id"],
                "name": donor["name"],
                "blood_type": donor["blood_type"],
                "phone": donor["phone"],
                "last_donation": donor["last_donation"]
            })
    
    post("notice", {"payload": str2hex(json.dumps(compatible_donors))})
    return "accept"

def action_validate_token(token_id):
    token = next((tk for tk in TOKENS if tk["id"] == token_id), None)
    if token and check_token_validity(token):
        post("notice", {"payload": str2hex(f"Token {token_id} is valid")})
        return "accept"
    else:
        post("report", {"payload": str2hex(f"Token {token_id} is invalid or expired")})
        return "reject"

def handle_advance(data):
    logger.info(f"Received advance request data {data}")
    try:
        payload = json.loads(hex2str(data["payload"]))
        logger.info(f"Decoded payload {payload}")
    
        action = payload.get("action")

        if action == "register_donor":
            donor_data = payload["donor_data"]
            registered_by = data["metadata"]["msg_sender"]
            return action_register_donor(donor_data, registered_by)

        elif action == "register_blood_bank":
            bank_data = payload["bank_data"]
            registered_by = data["metadata"]["msg_sender"]
            return action_register_blood_bank(bank_data, registered_by)

        elif action == "list_donors":
            return action_list_donors()

        elif action == "list_blood_banks":
            return action_list_blood_banks()

        elif action == "search_donors":
            blood_type = payload["blood_type"]
            return action_search_donors_by_blood_type(blood_type)

        elif action == "donation":
            donor_cpf = payload["donor_cpf"]
            issued_by = data["metadata"]["msg_sender"]
            return action_donation(donor_cpf, issued_by)

        elif action == "list_tokens":
            return action_list_tokens()

        elif action == "validate":
            token_id = payload["token_id"]
            return action_validate_token(token_id)

        logger.info(f"Unknown action {action}")
        return "accept"

    except Exception as e:
        post("report", {"payload": str2hex(str(e))})
        logger.info(f"Error processing advance request: {e}")
        return "reject"


def handle_inspect(data):
    logger.info(f"Received inspect request data {data}")
    return "accept"


handlers = {
    "advance_state": handle_advance,
    "inspect_state": handle_inspect,
}

finish = {"status": "accept"}

while True:
    logger.info("Sending finish")
    response = requests.post(rollup_server + "/finish", json=finish)
    logger.info(f"Received finish status {response.status_code}")
    if response.status_code == 202:
        logger.info("No pending rollup request, trying again")
    else:
        rollup_request = response.json()
        data = rollup_request["data"]
        handler = handlers[rollup_request["request_type"]]
        finish["status"] = handler(rollup_request["data"])
