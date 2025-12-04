import logging
import time
import google.auth
from google.auth.transport.requests import Request
import argparse
import requests
from requests.exceptions import HTTPError

parser = argparse.ArgumentParser(description='A script to create Google groups')
parser.add_argument('--customer_id', '-c', help='Google Customer ID e.g. C0123abcd', required=True)
parser.add_argument('--email', '-e', help='Email group to create', required=True)
parser.add_argument('--action', '-a', help='Action to take with group', choices=['CREATE', 'DELETE'], required=True)
parser.add_argument('--log', default='INFO', help='Set the logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)')
args = parser.parse_args()

logging.basicConfig(level=args.log.upper(), format='%(asctime)s - %(levelname)s - %(message)s')

EMAIL = args.email
CUSTOMER_ID = args.customer_id
ACTION = args.action
url = 'https://admin.googleapis.com/admin/directory/v1/groups'

def get_credentials():
    scopes = ['https://www.googleapis.com/auth/admin.directory.group']
    credentials, project_id = google.auth.default(scopes=scopes)
    credentials.refresh(Request())
    return credentials

def create_group(credentials):

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {credentials.token}"
    }    

    group = {
        "email": EMAIL
    }

    try:
        response = requests.post(url, headers=headers, json=group)
        response.raise_for_status() 
        data = response.json()
        logging.info(f"Created Group {data['email']}")
    except HTTPError as e:
        logging.error(f"HttpError Exception: {e.response.json()['error']['message']}")

def delete_group(credentials):

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {credentials.token}"
    }

    params = {
        "customer": CUSTOMER_ID,
        "userKey": EMAIL
    }

    #Iterate to address propogation time concern between CREATE and DELETE
    retries = 0
    max_retries=3
    delay_seconds=2
    while retries < max_retries:
        try:
            response = requests.get(url+'/'+EMAIL, headers=headers, params=params)
            if response.status_code in (403,404):
                logging.info(f"{EMAIL} Not Found Retrying in {delay_seconds} seconds...")
                time.sleep(delay_seconds)
                retries += 1
                continue
            userKey = response.json()
            response = requests.delete(url+'/'+userKey['id'], headers=headers)
            response.raise_for_status() 
            if response.status_code == 204:
                logging.info(f"Deleted Group {EMAIL}")
            return
        except KeyError as e:
            logging.error(f"KeyError Exception: {e}")

if __name__ == "__main__":
    credentials = get_credentials()

    logging.debug(f"Starting {ACTION} Processing for {EMAIL}")
    try:
        if ACTION == 'CREATE':
            create_group(credentials)
        elif ACTION == 'DELETE':
            delete_group(credentials)
        else:
            logging.error(f"Action argument was not provided")
        logging.debug(f"Completed {ACTION} Processing for {EMAIL}")
    except Exception as e:
        logging.error(f"Script failed unexpectedly: {e}", exc_info=True)