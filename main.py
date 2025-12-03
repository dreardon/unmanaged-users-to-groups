import json
import google.auth
from google.auth.transport.requests import Request
import googleapiclient.discovery
from googleapiclient.errors import HttpError
import argparse

parser = argparse.ArgumentParser(description='A script to create Google groups')
parser.add_argument('--customer_id', '-c', help='Google Customer ID e.g. C0123abcd', required=True)
parser.add_argument('--email', '-e', help='Email group to create', required=True)
parser.add_argument('--delete', '-d', help='Delete group after creation', action='store_true')
args = parser.parse_args()

email = args.email
customer_id = args.customer_id

def get_credentials():
    scopes = ['https://www.googleapis.com/auth/cloud-identity.groups']
    credentials, project_id = google.auth.default(scopes=scopes)
    credentials.refresh(Request())
    return credentials

def create_auth_service():
    credentials = get_credentials()

    service_name = 'cloudidentity'
    api_version = 'v1'
    service = googleapiclient.discovery.build(
        service_name,
        api_version,
        credentials=credentials,
        cache_discovery=False)
    
    return service

def create_group(email, customer_id, service):
    group = {
        "groupKey": {
            "id": ""
        },
        "parent": "",
        "labels": {
            "cloudidentity.googleapis.com/groups.discussion_forum": ""
        }
    }
    group['parent'] = "customers/{}".format(customer_id)
    group['groupKey']['id'] = email

    try:
        request = service.groups().create(body=group, initialGroupConfig="EMPTY")
        response = request.execute()
        result = "Created Group {} as {}".format(response['response']['groupKey']['id'], response['response']['name'])
    except HttpError as e:
        result = e._get_reason()  
    except Exception as e:  
        result = "Exception: {}".format(e)
    return result

def delete_group(email, service):
    try:
        group_request = service.groups().lookup(groupKey_id=email)
        group_response = group_request.execute()
        delete_request = service.groups().delete(name=group_response['name'])
        delete_request.execute()
        result = "Group {} ({}) was deleted".format(email, group_response['name'])
    except HttpError as e:
        result = e._get_reason()  
    except Exception as e:  
        result = "Exception: {}".format(e)
    return result    

if __name__ == "__main__":
    service = create_auth_service()

    result = create_group(email, customer_id, service)
    print(result)
    if args.delete:
        result = delete_group(email, service)
        print(result)