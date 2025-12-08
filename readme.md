# Google Unmanaged User Accounts, Scripted Takeback

## Overview

The project provides code which will generate a Google Group with the same name as the unmanaged consumer user. This will cause a conflict to occur and will initiate the [consumer account conflict action](https://docs.cloud.google.com/architecture/identity/evicting-consumer-accounts) desired by the organization.


## Background
It is possible that your organization's employees have been using consumer accounts to access Google services. Some of these consumer accounts might use a corporate email address such as alice@example.com as a primary or alternate email address.

<img src="./images/unmanaged_drive.png" width="1000">

Google has documentation that provides a number of ways to [evict consumer accounts](https://docs.cloud.google.com/architecture/identity/evicting-consumer-accounts) so that they do not continue to access Google services outside of the established organizational safeguards you've deployed in Cloud Identity.

## Google Disclaimer
This is not an officially supported Google product

## Setup

### User Permissions
- Designate a user or service account which will be running the Python code in the project
- Ensure this account has the correct access to Read, Create, and Delete groups in Google Admin.
    - This can be a custom role with the permissions below or a existing role such as "Groups Admin"

<img src="./images/role.png" width="800">


### Admin SDK API
Ensure the [Admin SDK API](https://developers.google.com/workspace/admin/directory/v1/guides) is enabled in the project from where this will be executed.

`gcloud services enable admin.googleapis.com --project $PROJECT_ID`
<img src="./images/admin_sdk.png" width="800">

### Conflicting Account Management
Inside of Google Admin, make sure the setting for conflicting accounts aligns with your expectations.
<img src="./images/conflicting_account_options.png" width="1000">

### Generate the Unmanaged User List (Optional)
Download the set of existing unmanaged users from Google Admin.

<img src="./images/unmanaged_users_csv.png" width="1000">


## Google Compute Engine (GCE) (Optional)

If running this from  with service account permissions, ensure the service account has the correct scope:
'https://www.googleapis.com/auth/admin.directory.group'. This should be the only scope that the service account needs, but it isn’t selectable via the Console…gcloud update command is below.

```bash
gcloud compute instances set-service-account [INSTANCE_NAME] \
    --scopes='https://www.googleapis.com/auth/admin.directory.group' \
    --service-account=[SERVICE_ACCOUNT_EMAIL] \
    --zone=[ZONE] \
    --project=[PROJECT_ID]
```

## Execute the Update
After installing the necessary requirements in `requirements.txt`

The python script can be run in two ways:
1) Create the group
    `python main.py -c [CUSTOMER_ID] -e [EMAIL] --action CREATE`
1) Delete the group
    `python main.py -c [CUSTOMER_ID] -e [EMAIL] --action DELETE`

An example script below will iterate the previously downloaded `unmanaged_users.csv` file and execute Option #1 and #2 from above.

```bash
#!/bin/bash

CUSTOMER_ID=[Cloud Identity ID e.g. C1234abcd]
PROJECT_ID=[Project ID]

while IFS=, read -r email rest; do
    if [[ "$email" == "User email [Required]" ]]; then
        continue
    fi
    python main.py -c "$CUSTOMER_ID" -e "$email" --action CREATE
    python main.py -c "$CUSTOMER_ID" -e "$email" --action DELETE

done < "./unmanaged_users.csv"
```

### Results
After running the script above, your "Conflicting Account Management" option will execute. For the setting shown above, "Replace conflicting unmanaged accounts with managed ones," the conflicting account is immediately renamed and the user will immediately be transitioned to the gtemp account. This will look like the screenshot below and follows the pattern [ORIGINAL_USERNAME]%[ORIGINAL_DOMAIN]@gtempaccount.com.

During the next log-in, the user will experience [this](https://docs.cloud.google.com/architecture/identity/evicting-consumer-accounts#renaming_the_user_account) account selection option
<img src="./images/unmanaged_drive.png" width="1000">
